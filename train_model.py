# ===============================
# Mental Health Model Training
# ===============================

import pandas as pd
import re
import nltk
import joblib

from nltk.corpus import stopwords
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

# download stopwords (only first time)
nltk.download('stopwords')

# load stopwords
stop_words = set(stopwords.words('english'))

# ---------------------------------
# 1. LOAD DATASET
# ---------------------------------
print("Loading dataset...")
df = pd.read_csv("dataset/mental_health.csv")

print("Dataset Loaded Successfully!")
print("Columns Found:", df.columns)
print("Total Records:", len(df))

# dataset must have columns: text and label
# (our generated dataset already has this)

# ---------------------------------
# 2. CLEAN TEXT
# ---------------------------------
def clean_text(text):
    text = str(text).lower()                 # lowercase
    text = re.sub(r'[^a-zA-Z ]', '', text)   # remove numbers & symbols
    words = text.split()
    words = [w for w in words if w not in stop_words]  # remove stopwords
    return " ".join(words)

print("Cleaning text data...")
df['text'] = df['text'].apply(clean_text)

# ---------------------------------
# 3. SPLIT DATA
# ---------------------------------
print("Splitting dataset...")
X_train, X_test, y_train, y_test = train_test_split(
    df['text'],
    df['label'],
    test_size=0.2,
    random_state=42
)

# ---------------------------------
# 4. TEXT → NUMERICAL (TF-IDF)
# ---------------------------------
print("Vectorizing text using TF-IDF...")
vectorizer = TfidfVectorizer(max_features=5000)

X_train_vec = vectorizer.fit_transform(X_train)
X_test_vec = vectorizer.transform(X_test)

# ---------------------------------
# 5. TRAIN MODEL
# ---------------------------------
print("Training Naive Bayes model...")
model = MultinomialNB()
model.fit(X_train_vec, y_train)

# ---------------------------------
# 6. TEST MODEL
# ---------------------------------
print("Testing model...")
predictions = model.predict(X_test_vec)

accuracy = accuracy_score(y_test, predictions)
print("\nModel Accuracy:", accuracy)

print("\nClassification Report:")
print(classification_report(y_test, predictions))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predictions))

# ---------------------------------
# 7. SAVE MODEL
# ---------------------------------
print("\nSaving model...")
joblib.dump(model, "model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")

print("Model saved as model.pkl")
print("Vectorizer saved as vectorizer.pkl")
print("\nTRAINING COMPLETE ✅")
