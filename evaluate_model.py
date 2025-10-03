# evaluate_model.py
import os
import pandas as pd
import numpy as np
from PIL import Image
import cv2
from deepface import DeepFace
from sklearn.metrics import accuracy_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# Path to the dataset
dataset_path = r"C:\Users\\91918\OneDrive\Desktop\emotion-music-player\archive"  # Update this path to your RAF dataset location

# Load train and test labels
train_labels = pd.read_csv(os.path.join(dataset_path, "train_label.csv"))
test_labels = pd.read_csv(os.path.join(dataset_path, "test_label.csv"))

def load_images(image_folder, labels_df):
    """
    Load images and labels from the dataset.
    """
    images = []
    labels = []

    for index, row in labels_df.iterrows():
        image_path = os.path.join(image_folder, row["filename"])
        image = Image.open(image_path)
        images.append(np.array(image))
        labels.append(row["label"])

    return np.array(images), np.array(labels)

def preprocess_face(image_np):
    """
    Preprocess the cropped face for emotion detection.
    """
    # Resize the image to 224x224 pixels
    resized_face = cv2.resize(image_np, (224, 224))

    # Convert to grayscale
    gray_face = cv2.cvtColor(resized_face, cv2.COLOR_BGR2GRAY)

    # Normalize the image (scale pixel values to [0, 1])
    normalized_face = gray_face / 255.0

    # Apply histogram equalization to enhance contrast
    equalized_face = cv2.equalizeHist((normalized_face * 255).astype(np.uint8))

    # Convert back to 3-channel image (DeepFace expects 3 channels)
    preprocessed_face = cv2.cvtColor(equalized_face, cv2.COLOR_GRAY2BGR)

    return preprocessed_face

def predict_emotions(images):
    """
    Predict emotions for a list of images using DeepFace.
    """
    y_pred = []

    for image in images:
        try:
            emotion_result = DeepFace.analyze(image, actions=['emotion'], enforce_detection=False, silent=True)
            if emotion_result and len(emotion_result) > 0:
                dominant_emotion = emotion_result[0]['dominant_emotion']
                y_pred.append(dominant_emotion)
            else:
                y_pred.append("unknown")
        except Exception as e:
            print(f"Error analyzing image: {e}")
            y_pred.append("unknown")

    return y_pred

# Load train and test images
train_images, train_labels = load_images(os.path.join(dataset_path, "dataset", "train"), train_labels)
test_images, test_labels = load_images(os.path.join(dataset_path, "dataset", "test"), test_labels)

# Preprocess train and test images
train_images_preprocessed = np.array([preprocess_face(image) for image in train_images])
test_images_preprocessed = np.array([preprocess_face(image) for image in test_images])

# Predict emotions for train and test images
train_pred = predict_emotions(train_images_preprocessed)
test_pred = predict_emotions(test_images_preprocessed)

# Map RAF labels to DeepFace labels
label_map = {
    1: "Surprised",
    2: "Fear",
    3: "Disgust",
    4: "Happy",
    5: "Sad",
    6: "Angry",
    7: "Neutral"
}

train_labels_mapped = [label_map[label] for label in train_labels]
test_labels_mapped = [label_map[label] for label in test_labels]

# Calculate accuracy
train_accuracy = accuracy_score(train_labels_mapped, train_pred)
test_accuracy = accuracy_score(test_labels_mapped, test_pred)
print(f"Train Accuracy: {train_accuracy * 100:.2f}%")
print(f"Test Accuracy: {test_accuracy * 100:.2f}%")

# Generate confusion matrix
conf_matrix = confusion_matrix(test_labels_mapped, test_pred, labels=["Surprised", "Fear", "Disgust", "Happy", "Sad", "Angry", "Neutral"])
print("Confusion Matrix:")
print(conf_matrix)

# Plot confusion matrix
plt.figure(figsize=(10, 7))
sns.heatmap(conf_matrix, annot=True, fmt='d', cmap='Blues', xticklabels=["Surprised", "Fear", "Disgust", "Happy", "Sad", "Angry", "Neutral"], yticklabels=["happy", "sad", "surprise", "fear", "disgust", "angry", "neutral"])
plt.xlabel('Predicted')
plt.ylabel('True')
plt.title('Confusion Matrix')
plt.show()

# Save results to a file
with open("results.txt", "w") as f:
    f.write(f"Train Accuracy: {train_accuracy * 100:.2f}%\n")
    f.write(f"Test Accuracy: {test_accuracy * 100:.2f}%\n")
    f.write("Confusion Matrix:\n")
    f.write(str(conf_matrix))