from flask import Flask, render_template, request, jsonify
import json
import numpy as np
import nltk
import joblib
import pickle
import tensorflow as tf
from tensorflow.keras.models import load_model
from sklearn.calibration import CalibratedClassifierCV
from sklearn.svm import LinearSVC
from scipy.special import softmax

# Initialize Flask app
app = Flask(__name__)
nltk.download('punkt_tab')

# Initialize stemmers
lancaster_stemmer = nltk.stem.LancasterStemmer()
porter_stemmer = nltk.stem.PorterStemmer()

# Load all models
neural_network_model = load_model("chatbotty/keras_model.h5")  # Neural Network model
knn_model = joblib.load("chatbotty/knn_model.joblib")  # KNN model
svm_model = joblib.load("chatbotty/svm_classifier_model.joblib")  # SVM model
random_forest_model = joblib.load(
    "chatbotty/random_forest_model.joblib"
)  # Random Forest model

# Load vectorizers (TF-IDF vectorizers used for SVM, Random Forest, and KNN)
vectorizer = joblib.load("chatbotty/consistent_tfidf_vectorizer.joblib")

# Load words and classes from pickle file
with open("chatbotty/cached_data.pkl", "rb") as f:
    words, classes, _ = pickle.load(f)

# Load intents JSON data
with open("chatbotty/final_chatbot_training_data.json", "r") as file:
    intents_data = json.load(file)

# Create a mapping from class indices to intent tags
class_to_tag = {i: intent["tag"] for i, intent in enumerate(intents_data["intents"])}

X_train_resampled = joblib.load('chatbotty/X_train_resampled.joblib')
y_train_resampled = joblib.load('chatbotty/y_train_resampled.joblib')
calibrated_svm_model = CalibratedClassifierCV(svm_model, method='sigmoid', cv='prefit')
calibrated_svm_model.fit(X_train_resampled, y_train_resampled)
# General preprocessing function
def preprocess_input(text, vectorizer, stemmer):
    tokens = nltk.word_tokenize(text)
    tokens = [stemmer.stem(token.lower()) for token in tokens]
    text = " ".join(tokens)
    feature_vector = vectorizer.transform([text])
    return feature_vector


# Preprocess input for neural network model (it does not use a vectorizer)
def preprocess_nn_input(text, words, stemmer):
    tokens = nltk.word_tokenize(text)
    tokens = [stemmer.stem(token.lower()) for token in tokens]
    feature_vector = np.zeros(len(words))
    for token in tokens:
        if token in words:
            index = words.index(token)
            feature_vector[index] = 1
    return feature_vector.reshape(1, -1)

def preprocess_svm_input(text, vectorizer, stemmer):
    tokens = nltk.word_tokenize(text)
    tokens = [stemmer.stem(token.lower()) for token in tokens]
    text = ' '.join(tokens)
    feature_vector = vectorizer.transform([text])
    return feature_vector

# Get response based on the predicted intent
def get_response(intent_tag, intents_data):
    for intent in intents_data["intents"]:
        if intent["tag"] == intent_tag:
            if intent["responses"]:
                return np.random.choice(intent["responses"])
            else:
                return "Sorry, I don't have a response for that intent."
    return "Sorry, I don't understand that."


# Get responses from each model
def get_neural_network_response(features):
    predictions = neural_network_model.predict(features)
    confidence = np.max(predictions[0])
    intent_index = np.argmax(predictions[0])
    return classes[intent_index], confidence


def get_svm_response(features):
    # Get decision values and apply calibration to get probabilities
    predictions_proba = calibrated_svm_model.predict_proba(features)
    
    # Get the highest confidence score and the predicted intent
    confidence = np.max(predictions_proba)
    intent_index = np.argmax(predictions_proba)
    intent_tag = class_to_tag.get(intent_index, "Unknown")
    
    return intent_tag, confidence



def get_knn_response(features):
    # KNN predict returns a NumPy array, we need to handle multiple dimensions
    predicted_class_indices = knn_model.predict(features)
    
    # If predicted_class_indices is a 2D array, extract the first element
    if predicted_class_indices.ndim == 2:
        predicted_class_index = predicted_class_indices[0, 0]
    else:
        predicted_class_index = predicted_class_indices[0]

    # Ensure it's an integer
    predicted_class_index = int(predicted_class_index)

    return class_to_tag.get(predicted_class_index, "Unknown"), 1.0  # KNN returns a clear prediction




def get_random_forest_response(features):
    # Get class probabilities from Random Forest model
    predictions_proba = random_forest_model.predict_proba(features)

    # Get the highest probability and corresponding class index
    confidence = np.max(predictions_proba)
    predicted_class_index = np.argmax(predictions_proba)

    # Safeguard against missing class indices
    intent_tag = class_to_tag.get(predicted_class_index, "Unknown")

    return intent_tag, confidence
# "telemetry.macMachineId": "f404ff6443549a40ccdb2c9657c4a2b974881cd671650eb8002a0f90596365f9",
#     "telemetry.sqmId": "{D2954172-BC07-47F6-AA11-7D91CD4317EE}",
#     "telemetry.machineId": "15dfbee8832e4572e9789198133f32dd7662bafab0ac4caff0783648a879f14d",
#     "telemetry.devDeviceId": "55168f7e-c934-4018-be68-61231a29fce4",


# Main Flask route for chat
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message")
    selected_algorithm = data.get("model", "neural-network")

    if user_message:
        # Preprocess input based on the selected algorithm
        if selected_algorithm == "neural-network":
            features = preprocess_nn_input(user_message, words, lancaster_stemmer)
            intent_tag, confidence = get_neural_network_response(features)
        else:
            features = preprocess_input(user_message, vectorizer, porter_stemmer)
            if selected_algorithm == "knn":
                intent_tag, confidence = get_knn_response(features)
            elif selected_algorithm == "svm":
                features = preprocess_svm_input(user_message, vectorizer, porter_stemmer)
                intent_tag, confidence = get_svm_response(features)
            elif selected_algorithm == "random-forest":
                intent_tag, confidence = get_random_forest_response(features)
            else:
                return jsonify({"response": "Invalid algorithm selected."})

        # Check confidence threshold and return response
        confidence_threshold = 0.6
        if confidence >= confidence_threshold:
            bot_response = get_response(intent_tag, intents_data)
        else:
            bot_response = "Sorry, your question is not within the scope of my answer. Please ask other questions."

        return jsonify({"response": bot_response})

    return jsonify({"response": "Error, no message received."})


if __name__ == "__main__":
    app.run(debug=True)
