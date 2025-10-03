import os
import cv2
from deepface import DeepFace
import numpy as np
from sklearn.metrics import confusion_matrix, accuracy_score
import matplotlib.pyplot as plt
import seaborn as sns

def evaluate_deepface_with_normalized_confusion(dataset_path):
    """Evaluates DeepFace and shows normalized confusion matrix."""

    true_labels = []
    predicted_labels = []
    failed_images = []

    emotion_classes = [d for d in os.listdir(dataset_path) if os.path.isdir(os.path.join(dataset_path, d))]

    for emotion in emotion_classes:
        emotion_dir = os.path.join(dataset_path, emotion)
        for image_file in os.listdir(emotion_dir):
            if not image_file.lower().endswith(('.png', '.jpg', '.jpeg')):
                continue
            image_path = os.path.join(emotion_dir, image_file)
            try:
                img = cv2.imread(image_path)
                if img is None:
                    continue
                analysis = DeepFace.analyze(img_path=img, actions=['emotion'], silent=True, enforce_detection=False)
                if analysis and len(analysis) > 0 and 'dominant_emotion' in analysis[0]:
                    dominant_emotion = analysis[0]['dominant_emotion']
                    true_labels.append(emotion)
                    predicted_labels.append(dominant_emotion)

                    if dominant_emotion != emotion:
                        print(f"Incorrectly Evaluated - Image: {image_path}, True: {emotion}, Predicted: {dominant_emotion}")
                        failed_images.append((image_path, emotion, dominant_emotion))
                else:
                    print(f"Incorrectly Evaluated - Image: {image_path}, True: {emotion}, Predicted: No face detected/analysis failed")
                    failed_images.append((image_path, emotion, "No face detected/analysis failed"))
            except Exception as e:
                print(f"Error processing {image_path}: {e}")
                print(f"Incorrectly Evaluated - Image: {image_path}, True: {emotion}, Predicted: Error: {e}")
                failed_images.append((image_path, emotion, f"Error: {e}"))

    if not true_labels:
        print("No valid data found.")
        return

    cm = confusion_matrix(true_labels, predicted_labels, labels=emotion_classes)
    accuracy = accuracy_score(true_labels, predicted_labels)

    # Normalize the confusion matrix
    cm_normalized = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]

    print(f"Accuracy: {accuracy}")
    print("Normalized Confusion Matrix:")
    print(cm_normalized)

    # Plot normalized confusion matrix
    plt.figure(figsize=(10, 8))
    sns.heatmap(cm_normalized, annot=True, fmt='.2f', cmap='Blues', xticklabels=emotion_classes, yticklabels=emotion_classes)
    plt.xlabel('Predicted Emotion')
    plt.ylabel('True Emotion')
    plt.title('Normalized Confusion Matrix')
    plt.show()

    return cm_normalized #return the normalized confusion matrix.

# Example Usage:
dataset_path = 'evaluation_dataset'
normalized_cm = evaluate_deepface_with_normalized_confusion(dataset_path)

# You can now use the normalized confusion matrix (normalized_cm) for further analysis.