import base64
import cv2
import numpy as np

CASCADE_PATH = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
face_cascade = cv2.CascadeClassifier(CASCADE_PATH)

def decode_base64_image(b64_string):
    if ',' in b64_string:
        b64_string = b64_string.split(',')[1]
    img_bytes = base64.b64decode(b64_string)
    img_array = np.frombuffer(img_bytes, dtype=np.uint8)
    return cv2.imdecode(img_array, cv2.IMREAD_COLOR)

def extract_face_roi(img):
    gray  = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
    )
    if len(faces) == 0:
        return None
    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    pad = int(0.2 * min(w, h))
    x1  = max(0, x - pad)
    y1  = max(0, y - pad)
    x2  = min(img.shape[1], x + w + pad)
    y2  = min(img.shape[0], y + h + pad)
    return img[y1:y2, x1:x2]

def compare_faces(img1, img2, threshold=0.55):
    size   = (128, 128)
    f1     = cv2.resize(img1, size)
    f2     = cv2.resize(img2, size)
    f1_hsv = cv2.cvtColor(f1, cv2.COLOR_BGR2HSV)
    f2_hsv = cv2.cvtColor(f2, cv2.COLOR_BGR2HSV)
    scores = []
    for ch in [0, 1]:
        h1 = cv2.calcHist([f1_hsv], [ch], None, [64], [0, 256])
        h2 = cv2.calcHist([f2_hsv], [ch], None, [64], [0, 256])
        cv2.normalize(h1, h1)
        cv2.normalize(h2, h2)
        scores.append(cv2.compareHist(h1, h2, cv2.HISTCMP_CORREL))
    g1  = cv2.cvtColor(f1, cv2.COLOR_BGR2GRAY)
    g2  = cv2.cvtColor(f2, cv2.COLOR_BGR2GRAY)
    hg1 = cv2.calcHist([g1], [0], None, [64], [0, 256])
    hg2 = cv2.calcHist([g2], [0], None, [64], [0, 256])
    cv2.normalize(hg1, hg1)
    cv2.normalize(hg2, hg2)
    scores.append(cv2.compareHist(hg1, hg2, cv2.HISTCMP_CORREL))
    avg = float(np.mean(scores))
    return avg >= threshold, round(avg * 100, 1)
