# 🎯 ResumeIQ — AI-Powered Resume Analyzer

> An intelligent resume matching and candidate ranking system built with Flask, XGBoost, Gemini AI, and Sentence Transformers.

Final Year Project | Department of Computer Science & Engineering

---

## 📌 Project Overview

ResumeIQ is a full-stack web application that uses machine learning and natural language processing to:

- Match candidate resumes against job descriptions with a semantic fit score
- Predict the most suitable job roles for a candidate using an XGBoost classifier
- Identify skill gaps and recommend Coursera courses to bridge them
- Allow HR teams to post job descriptions and batch-rank multiple resumes
- Provide role-based login for Candidates and HR Recruiters

---

## ✨ Features

### For Candidates
- Upload a resume PDF and paste a job description
- Get an overall **Fit Score** (0–100%) based on semantic skill matching
- View a detailed breakdown of matched and missing skills
- See top **predicted job roles** with confidence scores
- Receive **Coursera course recommendations** based on your skill gaps

### For HR / Recruiters
- Post and manage multiple job descriptions
- Upload batches of resumes for a selected JD
- View **ranked candidate results** sorted by fit score
- Expand each candidate to see their gaps, feedback, and suggested courses
- Delete JDs and manage the job board

### General
- **Secure login & registration** with role-based access (Candidate / HR)
- Passwords stored as SHA-256 hashes
- Easter egg system — try adding "konami code" or "works on my machine" to your resume!
- Responsive dark UI with sidebar navigation

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| ML — Role Prediction | XGBoost (TF-IDF + XGBClassifier pipeline) |
| ML — Skill Matching | Sentence Transformers (`all-MiniLM-L6-v2`) |
| NLP — JD Parsing | Google Gemini 2.5 Flash API |
| Course Recommender | TF-IDF Cosine Similarity on Coursera dataset |
| PDF Extraction | PyMuPDF (fitz), pdfplumber |
| Auth | Session-based with SHA-256 password hashing |
| Frontend | HTML5, CSS3, Vanilla JS (no frameworks needed) |
| Data Storage | JSON files (no database required) |

---

## 📁 Project Structure

```
resumeiq/
│
├── app.py                    # Main Flask application
├── train_model.py            # XGBoost model training script
├── easter_egg.py             # Hidden Easter egg module
├── requirements.txt          # Python dependencies
├── README.md                 # This file
│
├── templates/
│   ├── login.html            # Login page
│   ├── register.html         # Registration page
│   ├── user_dashboard.html   # Candidate dashboard
│   └── hr_dashboard.html     # HR recruiter dashboard
│
├── data/
│   ├── users.json            # User accounts (auto-created)
│   ├── job_descriptions.json # Posted JDs (auto-created)
│   ├── Coursera.csv          # ← Place your Coursera dataset here
│   └── results_<jd_id>.json  # Analysis results (auto-created)
│
├── models/
│   ├── pipeline.pkl          # Trained XGBoost pipeline (auto-created)
│   └── label_encoder.pkl     # Label encoder (auto-created)
│
└── uploads/                  # Temporary PDF storage (auto-created)
```

---

## ⚙️ Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/resumeiq.git
cd resumeiq
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set environment variables

Create a `.env` file or set these directly in your shell:

```bash
export GOOGLE_API_KEY="your_gemini_api_key_here"
export SECRET_KEY="any_random_secret_string"
```

To get a Gemini API key, visit: https://makersuite.google.com/app/apikey

### 5. Add the Coursera dataset

Place your `Coursera.csv` file inside the `data/` folder:

```
data/Coursera.csv
```

The CSV should have at minimum these columns: `Course Name`, `Skills`, `Course Rating`. An optional `Course URL` column will make courses clickable.

### 6. Train the XGBoost model

```bash
python train_model.py
```

You will need `UpdatedResumeDataSet.csv` (available on Kaggle). The script will save the trained model to `models/`.

> **Note:** If you skip this step, the app still runs but role prediction will be unavailable until a model is trained.

### 7. Run the application

```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 🔐 Default Accounts

Two demo accounts are automatically created on first run:

| Role | Username | Password |
|---|---|---|
| Candidate | `user` | `user123` |
| HR Recruiter | `admin` | `admin123` |

> Change these credentials before deploying to production.

---

## 🚀 How It Works

### Resume–JD Matching Pipeline

```
Resume PDF  →  PyMuPDF  →  Raw Text
                                  ↓
JD Text  →  Gemini API  →  Requirements Dict (skill: importance)
                                  ↓
               Sentence Transformers (all-MiniLM-L6-v2)
                                  ↓
              Cosine Similarity per skill → Match / No Match
                                  ↓
              Weighted Fit Score  +  Skill Gap Categories
```

### Role Prediction Pipeline

```
Resume Text  →  TF-IDF Vectorizer (3000 features, bigrams)
                         ↓
              XGBoost Classifier (300 estimators)
                         ↓
           Top-5 Predicted Roles with Confidence Scores
```

### Course Recommendation Pipeline

```
Skill Gaps List  →  TF-IDF Vectorizer on Coursera skills
                              ↓
           Cosine Similarity between gap skills & course skills
                              ↓
                  Top-5 Recommended Courses
```

---

## 📊 Dataset

| Dataset | Source | Purpose |
|---|---|---|
| UpdatedResumeDataSet.csv | Kaggle | Training the XGBoost role predictor |
| Coursera.csv | Kaggle / Custom | Course recommendation engine |

---

## 🔗 API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/login` | — | Login page |
| POST | `/login` | — | Authenticate user |
| GET | `/register` | — | Registration page |
| POST | `/register` | — | Create new account |
| GET | `/logout` | Any | Clear session |
| GET | `/user` | Candidate | Candidate dashboard |
| GET | `/hr` | HR | HR dashboard |
| POST | `/api/user/analyze` | Candidate | Analyze resume vs JD |
| POST | `/api/hr/post-jd` | HR | Post a new job description |
| POST | `/api/hr/analyze-resumes` | HR | Batch analyze resumes |
| GET | `/api/hr/get-results/<jd_id>` | HR | Fetch ranked results |
| DELETE | `/api/hr/delete-jd/<jd_id>` | HR | Delete a JD |
| POST | `/api/recommend-courses` | Any | Get course recommendations |

---

## 🥚 Easter Eggs

Hidden surprise analyses are triggered by specific phrases in a resume or JD:

| Trigger Phrase | Effect |
|---|---|
| `konami code` or `↑ ↑ ↓ ↓ ← → ← → B A` | 130% fit score + legendary analysis |
| `works on my machine` / `stack overflow` | Meme developer analysis |
| `hire me please` / `i am inevitable` | Maximum confidence mode |

---

## 🖥️ Screenshots

| Page | Description |
|---|---|
| Login | Dark glassmorphism split-panel login screen |
| Register | Role selection (Candidate / HR) with feature walkthrough |
| Candidate Dashboard | Animated fit score ring, skill gap chips, role bars, course cards |
| HR Dashboard | Tabbed JD manager, batch upload, ranked candidate table |

---

## 🧠 Model Performance

After training on `UpdatedResumeDataSet.csv` with XGBoost:

- **Algorithm:** XGBClassifier with TF-IDF (bigram, 3000 features)
- **Train/Test Split:** 80% / 20%
- **Typical Accuracy:** ~95–98% depending on dataset size and role balance
- Run `python train_model.py` to see the full classification report

---

## 🔮 Future Improvements

- Database integration (PostgreSQL / SQLite) for scalability
- Resume parsing with named entity recognition (NER)
- LinkedIn / GitHub profile integration
- Email notifications for HR when candidates apply
- Admin panel for user management
- Export results as PDF / Excel report

---

## 👥 Contributors

| Name | Role |
|---|---|
| [Your Name] | Full Stack Development, ML Integration |
| [Team Member 2] | Frontend Design, UI/UX |
| [Team Member 3] | Dataset Collection, Model Training |

---

## 📄 License

This project is submitted as part of the Final Year Project requirement for the Bachelor of Engineering / Bachelor of Technology degree. All rights reserved.

---

## 🙏 Acknowledgements

- [Kaggle](https://www.kaggle.com) — Resume and Coursera datasets
- [Google Gemini](https://deepmind.google/technologies/gemini/) — JD requirement extraction
- [Hugging Face](https://huggingface.co) — Sentence Transformers
- [XGBoost](https://xgboost.readthedocs.io/) — Gradient boosted classifier
- [Flask](https://flask.palletsprojects.com/) — Web framework

---

> *"The best candidate isn't always the one with the most skills — it's the one who fits the role."*
