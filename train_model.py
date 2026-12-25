"""
Model Training Script — XGBoost Resume Role Predictor
Run: python train_model.py
"""

import pandas as pd
import numpy as np
import re
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score

try:
    from xgboost import XGBClassifier
    XGBOOST_AVAILABLE = True
    print("✓ XGBoost found — using XGBClassifier")
except ImportError:
    from sklearn.linear_model import LogisticRegression
    XGBOOST_AVAILABLE = False
    print("⚠ XGBoost not installed (pip install xgboost). Falling back to LogisticRegression.")


def clean_text(text):
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'http\S+', '', text)
    text = re.sub(r'[^a-z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def load_and_prepare_data(csv_path1, csv_path2=None):
    print("Loading datasets...")
    df1 = pd.read_csv(csv_path1)
    df1 = df1.rename(columns={'Category': 'role', 'Resume': 'resume_text'})
    df1 = df1.dropna(subset=['role', 'resume_text'])
    print(f"Dataset 1: {len(df1)} records | {df1['role'].nunique()} unique roles")

    if csv_path2 and os.path.exists(csv_path2):
        df2 = pd.read_csv(csv_path2)
        df2 = df2.rename(columns={'job_role': 'role'})
        df2 = df2.dropna(subset=['role'])
        print(f"Dataset 2: {len(df2)} records")
        df = pd.merge(df1, df2, on='role', how='left')[['role', 'resume_text']].copy()
        print(f"Merged: {len(df)} records")
    else:
        df = df1[['role', 'resume_text']].copy()

    return df


def train_model(df, test_size=0.2, random_state=42):
    print("\nCleaning text...")
    df['clean_text'] = df['resume_text'].apply(clean_text)
    df = df[df['clean_text'].str.len() > 10]
    print(f"Records after cleaning: {len(df)}")

    print("Encoding labels...")
    le = LabelEncoder()
    y = le.fit_transform(df['role'])
    X = df['clean_text']
    print(f"Unique roles: {len(le.classes_)}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )
    print(f"Train: {len(X_train)} | Test: {len(X_test)}")

    print("\nBuilding TF-IDF features...")
    tfidf = TfidfVectorizer(max_features=3000, ngram_range=(1, 2), stop_words='english')
    X_train_tfidf = tfidf.fit_transform(X_train)
    X_test_tfidf = tfidf.transform(X_test)

    print("Training XGBoost classifier..." if XGBOOST_AVAILABLE else "Training Logistic Regression...")

    if XGBOOST_AVAILABLE:
        clf = XGBClassifier(
            n_estimators=300,
            max_depth=7,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            use_label_encoder=False,
            eval_metric='mlogloss',
            random_state=random_state,
            n_jobs=-1,
            verbosity=1
        )
    else:
        from sklearn.linear_model import LogisticRegression
        clf = LogisticRegression(max_iter=1000, random_state=random_state)

    clf.fit(X_train_tfidf, y_train)

    print("\nEvaluating...")
    y_pred = clf.predict(X_test_tfidf)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Accuracy: {accuracy:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred, target_names=le.classes_))

    # Wrap into pipeline for easy deployment
    pipeline = Pipeline([
        ('tfidf', tfidf),
        ('clf', clf)
    ])
    # Re-fit pipeline properly (pipeline needs fitting on raw text)
    # We re-train it as a pipeline now that we know it works
    print("\nRe-fitting full pipeline for deployment...")
    if XGBOOST_AVAILABLE:
        deploy_clf = XGBClassifier(
            n_estimators=300, max_depth=7, learning_rate=0.1,
            subsample=0.8, colsample_bytree=0.8,
            use_label_encoder=False, eval_metric='mlogloss',
            random_state=random_state, n_jobs=-1
        )
    else:
        from sklearn.linear_model import LogisticRegression
        deploy_clf = LogisticRegression(max_iter=1000, random_state=random_state)

    deploy_pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=3000, ngram_range=(1, 2), stop_words='english')),
        ('clf', deploy_clf)
    ])
    deploy_pipeline.fit(X, y)

    return deploy_pipeline, le


def save_models(pipeline, le, output_dir='models'):
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, 'pipeline.pkl'), 'wb') as f:
        pickle.dump(pipeline, f)
    with open(os.path.join(output_dir, 'label_encoder.pkl'), 'wb') as f:
        pickle.dump(le, f)
    print(f"\n✓ Pipeline saved to {output_dir}/pipeline.pkl")
    print(f"✓ Label encoder saved to {output_dir}/label_encoder.pkl")


def test_model(pipeline, le):
    sample = """
    Python Machine Learning Deep Learning TensorFlow PyTorch
    Data Analysis SQL Pandas NumPy Scikit-learn NLP Recommendation Systems
    Masters in Data Science, 3 years experience in ML engineering.
    """
    clean_sample = clean_text(sample)
    probs = pipeline.predict_proba([clean_sample])[0]
    top_idx = np.argsort(probs)[-5:][::-1]
    roles = le.inverse_transform(top_idx)
    scores = probs[top_idx]
    print("\nTop 5 Predicted Roles for sample resume:")
    for role, score in zip(roles, scores):
        print(f"  {role:35s} {score*100:.1f}%")


def main():
    print("=" * 60)
    print("XGBoost Resume Role Prediction — Training")
    print("=" * 60)

    dataset1_path = "./data/UpdatedResumeDataSet.csv"
    dataset2_path = "./data/candidate_job_role_dataset.csv"

    if not os.path.exists(dataset1_path):
        print(f"Dataset not found at {dataset1_path}")
        if not os.path.exists(dataset1_path):
            print("File not found. Exiting.")
            return

    df = load_and_prepare_data(dataset1_path, dataset2_path)
    pipeline, le = train_model(df)
    save_models(pipeline, le)
    test_model(pipeline, le)

    print("\n" + "=" * 60)
    print("TRAINING COMPLETE! Models saved to models/")
    print("Now run: python app.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
