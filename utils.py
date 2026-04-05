import cv2
import os
import pytesseract

# 🔥 SET TESSERACT PATH
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


# Frame extraction
def extract_frames(video_path, output_folder, fps_interval=1):
    os.makedirs(output_folder, exist_ok=True)
    cap = cv2.VideoCapture(video_path)
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    frame_count = 0
    saved_frames = []

    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        if frame_count % (fps * fps_interval) == 0:
            time_sec = frame_count // fps
            frame_path = os.path.join(output_folder, f"frame_{time_sec}.jpg")
            cv2.imwrite(frame_path, frame)
            saved_frames.append((frame_path, time_sec))

        frame_count += 1

    cap.release()
    return saved_frames


# 🔥 USE EXACT SAME OCR LOGIC AS test_ocr.py
def ocr_detect(image_path):
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    text = pytesseract.image_to_string(gray)

    print("OCR TEXT:", text)

    return text
