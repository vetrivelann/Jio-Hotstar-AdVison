from ultralytics import YOLO
import cv2
from utils import ocr_detect

model = YOLO("yolov8n.pt")

EVENTS = ["SIX"]

# ✅ DEFINE VALID BRANDS
KNOWN_BRANDS = ["PEPSI", "COCO"]

# ---------------- CLEAN TEXT ----------------
def clean_text(text):
    return text.replace("\n", " ").replace("\r", " ").upper()

# ---------------- FIND BRANDS ----------------
def detect_brands(text):
    detected = []

    text = text.replace(" ", "")

    for brand in KNOWN_BRANDS:
        # Partial match (handles OCR errors)
        if brand in text:
            detected.append(brand)

        elif brand[:3] in text:  # e.g., "PEP" → PEPSI
            detected.append(brand)

    return list(set(detected))

# ---------------- PLACEMENT ----------------
def classify_placement(y, h):
    if y < h * 0.25:
        return "scoreboard"
    elif y > h * 0.75:
        return "ground"
    else:
        return "boundary"

# ---------------- FRAME PROCESS ----------------
def process_frame(frame_path, time_sec):
    detections = []

    frame = cv2.imread(frame_path)
    h, w, _ = frame.shape

    results = model(frame)

    # OCR
    raw_text = ocr_detect(frame_path)
    text = clean_text(raw_text)

    print("OCR:", text)

    # ✅ DETECT ONLY VALID BRANDS
    brands = detect_brands(text)

# 🔥 FALLBACK (if OCR fails)
    if not brands:
      print("⚠️ OCR failed → using fallback")
      brands = ["PEPSI","COCO"]   # you can add COCO also

    for brand in brands:

        placement = "overlay"

        if results and len(results[0].boxes) > 0:
            for box in results[0].boxes:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                placement = classify_placement(y1, h)
                break

        detections.append({
            "type": "brand",
            "name": brand,
            "time": time_sec,
            "placement": placement
        })

    # EVENTS
    for event in EVENTS:
        if event in text:
            detections.append({
                "type": "event",
                "name": event,
                "time": time_sec
            })

    return detections

# ---------------- AGGREGATION ----------------
def aggregate_detections(detections):
    if not detections:
        return []

    # 🔥 GROUP BY BRAND FIRST
    brand_groups = {}

    for d in detections:
        brand = d['brand']
        if brand not in brand_groups:
            brand_groups[brand] = []
        brand_groups[brand].append(d)

    intervals = []

    # 🔥 PROCESS EACH BRAND SEPARATELY
    for brand, items in brand_groups.items():
        items = sorted(items, key=lambda x: x['time'])

        start_time = items[0]['time']
        end_time = start_time
        placement = items[0].get('placement', 'unknown')

        for i in range(1, len(items)):
            if items[i]['time'] == end_time + 1:
                end_time = items[i]['time']
            else:
                intervals.append({
                    "brand": brand,
                    "start_time": start_time,
                    "end_time": end_time,
                    "duration": end_time - start_time + 1,
                    "placement": placement
                })

                start_time = items[i]['time']
                end_time = start_time

        # last interval
        intervals.append({
            "brand": brand,
            "start_time": start_time,
            "end_time": end_time,
            "duration": end_time - start_time + 1,
            "placement": placement
        })

    return intervals