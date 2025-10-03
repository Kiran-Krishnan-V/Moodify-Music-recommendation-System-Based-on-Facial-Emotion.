from flask import Flask, request, jsonify
from flask_cors import CORS
from deepface import DeepFace
import numpy as np
from PIL import Image
import cv2
import mediapipe as mp
import io
import base64
import logging

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

logging.basicConfig(level=logging.INFO)  # Configure logging

def detect_faces_mediapipe(image_np):
    with mp.solutions.face_detection.FaceDetection(min_detection_confidence=0.5) as face_detection:
        results = face_detection.process(cv2.cvtColor(image_np, cv2.COLOR_BGR2RGB))
        if results.detections:
            faces = []
            for detection in results.detections:
                bboxC = detection.location_data.relative_bounding_box
                ih, iw, ic = image_np.shape
                bbox = int(bboxC.xmin * iw), int(bboxC.ymin * ih), int(bboxC.width * iw), int(bboxC.height * ih)
                faces.append(bbox)
            return faces
        else:
            return []

def preprocess_face(image_np):
    resized_face = cv2.resize(image_np, (224, 224))
    gray_face = cv2.cvtColor(resized_face, cv2.COLOR_BGR2GRAY)
    normalized_face = gray_face / 255.0
    equalized_face = cv2.equalizeHist((normalized_face * 255).astype(np.uint8))
    preprocessed_face = cv2.cvtColor(equalized_face, cv2.COLOR_GRAY2BGR)
    return preprocessed_face

@app.route('/emotion', methods=['POST'])
def detect_emotion():
    try:
        data = request.get_json()
        if 'image' not in data:
            return jsonify({'error': 'No image data found in request'}), 400
        try:
            img_bytes = base64.b64decode(data['image'].split(',')[1])
            img = Image.open(io.BytesIO(img_bytes))
            img_np = np.array(img)
            img_cv2 = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
        except Exception as image_error:
            logging.error(f"Image processing error: {image_error}")
            return jsonify({'error': 'Invalid image data'}), 400

        faces = detect_faces_mediapipe(img_cv2)
        if not faces or len(faces) == 0:
            return jsonify({'emotion': 'no_face'})
        emotions = []
        for (x, y, w, h) in faces:
            cropped_face = img_np[y:y+h, x:x+w]
            if cropped_face.size > 0:
                try:
                    preprocessed_face = preprocess_face(cropped_face)
                    emotion_result = DeepFace.analyze(preprocessed_face, actions=['emotion'], enforce_detection=False, silent=True)
                    if emotion_result and len(emotion_result) > 0:
                        dominant_emotion = emotion_result[0]['dominant_emotion']
                        emotion_confidence = emotion_result[0]['emotion'][dominant_emotion]
                        confidence_threshold = 70
                        if emotion_confidence >= confidence_threshold:
                            emotions.append(dominant_emotion)
                        else:
                            logging.info("Low confidence, ignoring prediction")
                except Exception as deepface_error:
                    logging.error(f"DeepFace Error: {deepface_error}")
        if emotions:
            dominant_emotion = max(set(emotions), key=emotions.count)
            return jsonify({'emotion': dominant_emotion})
        else:
            logging.info("No valid emotions detected after confidence check.")
            return jsonify({'emotion': 'no_face'})
    except Exception as e:
        logging.error(f"General error: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    logging.info("Flask app about to run.")
    app.run(debug=True)