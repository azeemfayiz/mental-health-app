# Mental Health Prediction Loader
import nltk
import os

nltk_data_path = os.path.join(os.getcwd(), "nltk_data")
os.makedirs(nltk_data_path, exist_ok=True)
nltk.data.path.append(nltk_data_path)

nltk.download('stopwords', download_dir=nltk_data_path)

import joblib
import os
import re
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer

# load stopwords & stemmer
stop_words = set(stopwords.words('english'))
stemmer = PorterStemmer()

# correct path to model files
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, "model.pkl")
vectorizer_path = os.path.join(BASE_DIR, "vectorizer.pkl")

# load trained model
model = joblib.load(model_path)
vectorizer = joblib.load(vectorizer_path)


# SAME preprocessing used during training
def clean_text(text):
    text = str(text).lower()
    text = re.sub(r'[^a-zA-Z ]', '', text)
    words = text.split()
    words = [stemmer.stem(w) for w in words if w not in stop_words]
    return " ".join(words)


def predict_mental_health(text):
    text = clean_text(text)
    text_vec = vectorizer.transform([text])
    prediction = model.predict(text_vec)
    return prediction[0]
