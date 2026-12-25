from easter_egg import check_for_easter_eggs, get_secret_analysis, print_developer_message
import os
import json
import re
import pickle
import hashlib
import secrets
from datetime import datetime
from functools import wraps
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
import pdfplumber
import fitz  # PyMuPDF
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from werkzeug.utils import secure_filename
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.pipeline import Pipeline
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer, util
import google.generativeai as genai



# XGBoost
try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
except ImportError:
    from sklearn.linear_model import LogisticRegression
    XGBOOST_AVAILABLE = False
    print("⚠ XGBoost not installed, falling back to LogisticRegression")

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", secrets.token_hex(32))
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('models', exist_ok=True)
os.makedirs('data', exist_ok=True)

# Global models
pipeline = None
le = None
embedder = None
llm = None
df_courses = None

# Configure Gemini
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "AIzaSyABCkhgnb_OyvMoFC-mcdatRfOI_u8gVZU")
genai.configure(api_key=GOOGLE_API_KEY)

USERS_FILE = 'data/users.json'

def load_users() -> dict:
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_users(users: dict):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2)

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(username: str, password: str, role: str = 'user') -> bool:
    """Returns True if created, False if username taken"""
    users = load_users()
    if username in users:
        return False
    users[username] = {
        'password': hash_password(password),
        'role': role,
        'created_at': datetime.now().isoformat()
    }
    save_users(users)
    return True

def verify_user(username: str, password: str) -> dict | None:
    """Returns user dict or None"""
    users = load_users()
    user = users.get(username)
    if user and user['password'] == hash_password(password):
        return user
    return None

# Seed default accounts on first run
def seed_default_users():
    users = load_users()
    if 'admin' not in users:
        create_user('admin', 'admin123', 'hr')
    if 'user' not in users:
        create_user('user', 'user123', 'user')

# ==========================================
# AUTH DECORATORS
# ==========================================

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def hr_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'username' not in session:
            return redirect(url_for('login'))
        if session.get('role') != 'hr':
            flash('HR access required.', 'error')
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated

# ==========================================
# MODEL INITIALIZATION
# ==========================================

def initialize_models():
    global pipeline, le, embedder, llm, df_courses

    print("Initializing models...")

    # Role prediction model
    try:
        with open('models/pipeline.pkl', 'rb') as f:
            pipeline = pickle.load(f)
        with open('models/label_encoder.pkl', 'rb') as f:
            le = pickle.load(f)
        print("✓ Loaded trained XGBoost pipeline")
    except FileNotFoundError:
        print("⚠ Trained models not found. Run train_model.py first.")
        le = LabelEncoder()
        if XGBOOST_AVAILABLE:
            clf = XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.1,
                use_label_encoder=False,
                eval_metric='mlogloss',
                random_state=42
            )
        else:
            from sklearn.linear_model import LogisticRegression
            clf = LogisticRegression(max_iter=1000, random_state=42)

        pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(max_features=3000, ngram_range=(1, 2), stop_words='english')),
            ('clf', clf)
        ])

    # Sentence embedder
    embedder = SentenceTransformer("all-MiniLM-L6-v2")

    # Gemini LLM
    llm = genai.GenerativeModel("models/gemini-2.5-flash")

    # Course recommender dataset
    load_courses_dataset()

    print("✓ All models initialized!")

def load_courses_dataset(path: str = 'data/Coursera.csv'):
    global df_courses
    if os.path.exists(path):
        df_courses = pd.read_csv(path)
        df_courses['skills_clean'] = df_courses['Skills'].apply(
            lambda x: re.sub(r'[^a-zA-Z\s]', ' ', str(x).lower())
        )
        print(f"✓ Loaded {len(df_courses)} courses")
    else:
        print("⚠ Coursera.csv not found at data/Coursera.csv — course recommendations disabled")
        df_courses = None

# ==========================================
# TEXT UTILITIES
# ==========================================

def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def extract_pdf_text_pdfplumber(pdf_path: str) -> str:
    with pdfplumber.open(pdf_path) as pdf:
        text = ' '.join(page.extract_text() or '' for page in pdf.pages)
    return text

def extract_pdf_text_pymupdf(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    text = "".join(page.get_text() for page in doc)
    doc.close()
    return text.strip()

# ==========================================
# COURSE RECOMMENDER
# ==========================================

def recommend_courses(skills_list: List[str], top_k: int = 5) -> List[Dict]:
    """Recommend Coursera courses based on skill gaps"""
    if df_courses is None or df_courses.empty:
        return []

    skills_str = ' '.join(skills_list).lower()
    skills_str = re.sub(r'[^a-zA-Z\s]', ' ', skills_str)

    vectorizer = TfidfVectorizer(stop_words='english', max_features=2000)
    course_texts = df_courses['skills_clean'].tolist()
    all_docs = course_texts + [skills_str]

    tfidf = vectorizer.fit_transform(all_docs)
    sims = cosine_similarity(tfidf[-1:], tfidf[:-1])[0]

    top_idx = sims.argsort()[-top_k:][::-1]
    
    results = []
    for i, idx in enumerate(top_idx):
        row = df_courses.iloc[idx]
        results.append({
            'rank': i + 1,
            'course_name': str(row.get('Course Name', 'Unknown')),
            'rating': float(row['Course Rating']) if pd.notna(row.get('Course Rating')) else None,
            'match_score': round(float(sims[idx]), 3),
            'url': str(row.get('Course URL', '')) if 'Course URL' in df_courses.columns else ''
        })
    
    return results

# ==========================================
# ROLE PREDICTION
# ==========================================

def predict_top_roles(resume_text: str, top_k: int = 5) -> List[Dict]:
    if pipeline is None or le is None or not hasattr(le, 'classes_'):
        return [{'role': 'Model not trained yet — run train_model.py', 'confidence': 0.0}]
    try:
        clean_resume = clean_text(resume_text)
        probs = pipeline.predict_proba([clean_resume])[0]
        top_idx = np.argsort(probs)[-top_k:][::-1]
        roles = le.inverse_transform(top_idx)
        scores = probs[top_idx]
        return [{'role': r, 'confidence': round(float(s), 3)} for r, s in zip(roles, scores)]
    except Exception as e:
        print(f"Role prediction error: {e}")
        return [{'role': 'Role prediction error', 'confidence': 0.0}]

def pdf_to_top_roles(pdf_path: str, top_k: int = 5) -> List[Dict]:
    try:
        text = extract_pdf_text_pdfplumber(pdf_path)
        return predict_top_roles(text, top_k)
    except Exception as e:
        print(f"PDF role prediction error: {e}")
        return [{'role': 'Error reading PDF', 'confidence': 0.0}]

# ==========================================
# JD ANALYSIS
# ==========================================

def extract_jd_requirements(jd_text: str) -> Dict[str, float]:
    prompt = f"""
Extract job requirements strictly as valid JSON.

FORMAT (no markdown, no text):
{{
  "requirements": [
    {{"name": "skill name", "importance": 0.0}}
  ]
}}

Rules:
- Skills, tools, experience only
- Name: 2–5 words
- Importance: 0.0–1.0

JOB DESCRIPTION:
{jd_text[:3000]}
"""
    try:
        response = llm.generate_content(prompt)
        content = response.text.strip()
        start = content.find("{")
        end = content.rfind("}") + 1
        json_text = content[start:end]
        data = json.loads(json_text)
        return {
            item["name"].lower(): round(float(item["importance"]), 2)
            for item in data.get("requirements", [])
            if item.get("name")
        }
    except Exception as e:
        print(f"JD extraction error: {e}")
        return {}

def match_requirements(resume_text: str, jd_requirements: Dict[str, float], threshold: float = 0.55) -> Dict:
    sentences = [s.strip() for s in re.split(r"[.\n]", resume_text) if len(s.strip()) > 15]
    if not sentences:
        return {}

    sentence_embeds = embedder.encode(sentences, convert_to_tensor=True)
    results = {}

    for skill, importance in jd_requirements.items():
        query_embed = embedder.encode(f"{skill} experience", convert_to_tensor=True)
        scores = util.cos_sim(query_embed, sentence_embeds)[0]
        max_score = float(scores.max())
        results[skill] = {
            "matched": max_score >= threshold,
            "score": round(max_score, 3),
            "importance": importance,
        }
    return results

def calculate_fit_score(evidence: Dict) -> float:
    total_weight = sum(e["importance"] for e in evidence.values())
    if total_weight == 0:
        return 0.0
    matched_weight = sum(e["importance"] for e in evidence.values() if e["matched"])
    return round(100 * matched_weight / total_weight, 1)

def identify_skill_gaps(evidence: Dict) -> Dict:
    return {
        "core_gaps": [s for s, d in evidence.items() if not d["matched"] and d["importance"] >= 0.8],
        "important_gaps": [s for s, d in evidence.items() if not d["matched"] and 0.6 <= d["importance"] < 0.8],
        "optional_gaps": [s for s, d in evidence.items() if not d["matched"] and d["importance"] < 0.6],
    }

def analyze_resume_jd_match(resume_path: str, jd_text: str) -> Dict:
    resume_text = extract_pdf_text_pymupdf(resume_path)
    jd_requirements = extract_jd_requirements(jd_text)
    evidence = match_requirements(resume_text, jd_requirements)
    fit_score = calculate_fit_score(evidence)
    skill_gaps = identify_skill_gaps(evidence)
    matched_count = sum(1 for e in evidence.values() if e["matched"])
    total_count = len(evidence)

    # Get all skill gaps for course recommendation
    all_gaps = (skill_gaps['core_gaps'] + skill_gaps['important_gaps'] + skill_gaps['optional_gaps'])
    course_recommendations = recommend_courses(all_gaps, top_k=5) if all_gaps else []

    return {
        "resume_path": resume_path,
        "fit_score": fit_score,
        "matched": matched_count,
        "total": total_count,
        "evidence": evidence,
        "skill_gaps": skill_gaps,
        "jd_requirements": jd_requirements,
        "course_recommendations": course_recommendations
    }

def generate_human_feedback(result: dict) -> str:
    fit_score = result["fit_score"]
    gaps = result.get("skill_gaps", {})
    core_gaps = gaps.get("core_gaps", [])
    important_gaps = gaps.get("important_gaps", [])
    evidence = result.get("evidence", {})

    feedback = []

    if fit_score >= 75:
        feedback.append(f"The candidate shows strong alignment with the job requirements, achieving an overall fit score of {fit_score}%.")
    elif fit_score >= 55:
        feedback.append(f"The candidate demonstrates moderate alignment with the role, with an overall fit score of {fit_score}%.")
    else:
        feedback.append(f"The candidate currently shows limited alignment with the role, with a fit score of {fit_score}%.")

    strengths = [s for s, d in evidence.items() if d["matched"] and d["importance"] >= 0.7]
    if strengths:
        feedback.append("Key strengths include demonstrated experience in " + ", ".join(strengths[:4]) + ".")

    if core_gaps:
        feedback.append(
            "However, the candidate lacks clear evidence for critical requirements such as "
            + ", ".join(core_gaps)
            + ", which significantly impacts suitability for this role."
        )

    if important_gaps:
        feedback.append(
            "Additional development in areas like "
            + ", ".join(important_gaps)
            + " would further strengthen the candidate's profile."
        )

    feedback.append("Overall, the candidate demonstrates a solid foundation with identifiable opportunities for targeted skill development.")
    return " ".join(feedback)

# ==========================================
# AUTH ROUTES
# ==========================================

@app.route('/')
def index():
    if 'username' in session:
        if session.get('role') == 'hr':
            return redirect(url_for('hr_dashboard'))
        return redirect(url_for('user_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = verify_user(username, password)
        if user:
            session['username'] = username
            session['role'] = user['role']
            if user['role'] == 'hr':
                return redirect(url_for('hr_dashboard'))
            return redirect(url_for('user_dashboard'))
        flash('Invalid username or password.', 'error')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        role = request.form.get('role', 'user')

        if not username or not password:
            flash('Username and password are required.', 'error')
        elif password != confirm:
            flash('Passwords do not match.', 'error')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
        elif role not in ('user', 'hr'):
            flash('Invalid role selected.', 'error')
        elif not create_user(username, password, role):
            flash('Username already taken.', 'error')
        else:
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ==========================================
# DASHBOARD ROUTES
# ==========================================

@app.route('/user')
@login_required
def user_dashboard():
    return render_template('user_dashboard.html', username=session.get('username'))

@app.route('/hr')
@hr_required
def hr_dashboard():
    jd_file = 'data/job_descriptions.json'
    jds = []
    if os.path.exists(jd_file):
        with open(jd_file, 'r') as f:
            jds = json.load(f)
    return render_template('hr_dashboard.html', jds=jds, username=session.get('username'))

# ==========================================
# USER API
# ==========================================

@app.route('/api/user/analyze', methods=['POST'])
@login_required
def user_analyze_resume():
    if 'resume' not in request.files:
        return jsonify({'error': 'No resume file uploaded'}), 400

    file = request.files['resume']
    jd_text = request.form.get('jd_text', '')

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    if not jd_text:
        return jsonify({'error': 'No job description provided'}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    try:
        resume_text = extract_pdf_text_pymupdf(filepath)
        egg_type = check_for_easter_eggs(resume_text, jd_text)

        if egg_type:
            result = get_secret_analysis(egg_type)
        else:
            result = analyze_resume_jd_match(filepath, jd_text)
            result['human_feedback'] = generate_human_feedback(result)
            result['predicted_roles'] = pdf_to_top_roles(filepath)

        return jsonify(result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)

# ==========================================
# HR API
# ==========================================

@app.route('/api/hr/post-jd', methods=['POST'])
@hr_required
def hr_post_jd():
    data = request.json
    jd_text = data.get('jd_text', '')
    jd_title = data.get('jd_title', 'Untitled Position')

    if not jd_text:
        return jsonify({'error': 'No job description provided'}), 400

    jd_entry = {
        'id': datetime.now().strftime('%Y%m%d%H%M%S'),
        'title': jd_title,
        'description': jd_text,
        'created_at': datetime.now().isoformat(),
        'resumes_analyzed': 0
    }

    jd_file = 'data/job_descriptions.json'
    jds = []
    if os.path.exists(jd_file):
        with open(jd_file, 'r') as f:
            jds = json.load(f)

    jds.append(jd_entry)
    with open(jd_file, 'w') as f:
        json.dump(jds, f, indent=2)

    return jsonify({'success': True, 'jd_id': jd_entry['id']})

@app.route('/api/hr/analyze-resumes', methods=['POST'])
@hr_required
def hr_analyze_resumes():
    if 'resumes' not in request.files:
        return jsonify({'error': 'No resumes uploaded'}), 400

    jd_id = request.form.get('jd_id', '')
    if not jd_id:
        return jsonify({'error': 'No JD ID provided'}), 400

    jd_file = 'data/job_descriptions.json'
    if not os.path.exists(jd_file):
        return jsonify({'error': 'JD not found'}), 404

    with open(jd_file, 'r') as f:
        jds = json.load(f)

    jd = next((j for j in jds if j['id'] == jd_id), None)
    if not jd:
        return jsonify({'error': 'JD not found'}), 404

    jd_text = jd['description']
    files = request.files.getlist('resumes')
    results = []

    for file in files:
        if file.filename == '':
            continue

        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        try:
            result = analyze_resume_jd_match(filepath, jd_text)
            result['resume_name'] = filename
            result['human_feedback'] = generate_human_feedback(result)
            result['predicted_roles'] = pdf_to_top_roles(filepath)
            results.append(result)
        except Exception as e:
            print(f"Error analyzing {filename}: {e}")
        finally:
            if os.path.exists(filepath):
                os.remove(filepath)

    results.sort(key=lambda x: x['fit_score'], reverse=True)

    results_file = f'data/results_{jd_id}.json'
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)

    for j in jds:
        if j['id'] == jd_id:
            j['resumes_analyzed'] = len(results)

    with open(jd_file, 'w') as f:
        json.dump(jds, f, indent=2)

    return jsonify({'success': True, 'total_resumes': len(results), 'ranked_results': results})

@app.route('/api/hr/get-results/<jd_id>')
@hr_required
def hr_get_results(jd_id):
    results_file = f'data/results_{jd_id}.json'
    if not os.path.exists(results_file):
        return jsonify({'error': 'No results found'}), 404
    with open(results_file, 'r') as f:
        results = json.load(f)
    return jsonify(results)

@app.route('/api/hr/delete-jd/<jd_id>', methods=['DELETE'])
@hr_required
def hr_delete_jd(jd_id):
    jd_file = 'data/job_descriptions.json'
    if not os.path.exists(jd_file):
        return jsonify({'error': 'Not found'}), 404
    with open(jd_file, 'r') as f:
        jds = json.load(f)
    jds = [j for j in jds if j['id'] != jd_id]
    with open(jd_file, 'w') as f:
        json.dump(jds, f, indent=2)
    results_file = f'data/results_{jd_id}.json'
    if os.path.exists(results_file):
        os.remove(results_file)
    return jsonify({'success': True})

# ==========================================
# COURSE RECOMMENDATION API
# ==========================================

@app.route('/api/recommend-courses', methods=['POST'])
@login_required
def api_recommend_courses():
    data = request.json
    skills = data.get('skills', [])
    if not skills:
        return jsonify({'error': 'No skills provided'}), 400
    courses = recommend_courses(skills, top_k=5)
    return jsonify({'courses': courses})

# ==========================================
# ENTRY POINT
# ==========================================

if __name__ == '__main__':
    print_developer_message()
    seed_default_users()
    initialize_models()
    app.run(debug=True, host='0.0.0.0', port=5000)
