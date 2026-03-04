import cv2
import numpy as np
from mtcnn import MTCNN
from keras_facenet import FaceNet
import tkinter as tk
from tkinter import messagebox
import os
import time

AUTHORIZED_IMAGE_PATH = "authorized/anne.jpg"
SECURE_FILE = "secure_file.txt"

print("Initializing face recognition models...")
embedder = FaceNet()
detector = MTCNN()

def show_popup(title, message):
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    messagebox.showinfo(title, message)
    root.destroy()

def authenticate():
    print("Starting authentication...")

    # Load authorized image
    auth_img = cv2.imread(AUTHORIZED_IMAGE_PATH)
    if auth_img is None:
        show_popup("Error", "Authorized image not found!")
        return False

    auth_img = cv2.cvtColor(auth_img, cv2.COLOR_BGR2RGB)
    faces = detector.detect_faces(auth_img)
    if not faces:
        show_popup("Error", "No face detected in authorized image!")
        return False

    x, y, w, h = faces[0]['box']
    auth_face = auth_img[y:y+h, x:x+w]
    auth_face = cv2.resize(auth_face, (160, 160))
    auth_face = auth_face.astype('float32')
    auth_embedding = embedder.embeddings([auth_face])[0]

    print("Opening camera...")
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        show_popup("Error", "Camera not accessible")
        return False

    cv2.namedWindow("Face Authentication")
    time.sleep(1)

    start_time = time.time()
    match_count = 0
    required_matches = 10
    threshold = 0.35

    print("Entering camera loop...")
    while True:
        ret, frame = cap.read()
        if not ret:
            continue

        cv2.imshow("Face Authentication", frame)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        faces_detected = detector.detect_faces(rgb)

        if faces_detected:
            x, y, w, h = faces_detected[0]['box']
            face = rgb[y:y+h, x:x+w]

            try:
                face = cv2.resize(face, (160, 160))
                face = face.astype('float32') 
            except:
                continue

            embedding = embedder.embeddings([face])[0]
            distance = np.linalg.norm(auth_embedding - embedding)
            print("Distance:", distance)

            if distance < threshold:
                match_count += 1
            else:
                match_count = 0

            if match_count >= required_matches:
                cap.release()
                cv2.destroyAllWindows()
                show_popup("Access Granted", "Face matched. Access granted.")
                if os.path.exists(SECURE_FILE):
                    os.startfile(SECURE_FILE)
                else:
                    show_popup("Error", "Secure file not found!")
                return True

        if time.time() - start_time > 25:
            cap.release()
            cv2.destroyAllWindows()
            show_popup("Access Denied", "Face not matched. Access denied.")
            return False

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    return False
