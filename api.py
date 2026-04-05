from fastapi import FastAPI, UploadFile, File
import shutil
import os

from utils import extract_frames
from processing import process_frame, aggregate_detections
from database import insert_data

app = FastAPI()

UPLOAD_FOLDER = "data/uploads"
FRAME_FOLDER = "data/frames"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------------- UPLOAD VIDEO ----------------
@app.post("/upload")
def upload_video(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {
        "message": "Video uploaded successfully",
        "filename": file.filename
    }


# ---------------- RUN DETECTION ----------------
@app.post("/detect")
def run_detection(filename: str):
    video_path = os.path.join(UPLOAD_FOLDER, filename)

    frames = extract_frames(video_path, FRAME_FOLDER)

    all_detections = []

    for frame_path, time_sec in frames:
        dets = process_frame(frame_path, time_sec)
        all_detections.extend(dets)

    # Filter only brands
    brand_format = [
        {
            "brand": d["name"],
            "time": d["time"],
            "placement": d.get("placement", "unknown")
        }
        for d in all_detections if d["type"] == "brand"
    ]

    aggregated = aggregate_detections(brand_format)

    # Save to DB
    for item in aggregated:
        insert_data(
            item['brand'],
            item['start_time'],
            item['end_time'],
            item['duration'],
            item.get('placement', 'unknown')
        )

    return {
        "message": "Detection completed",
        "results": aggregated
    }


# ---------------- GET RESULTS ----------------
@app.get("/results")
def get_results():
    from database import fetch_all_data

    rows = fetch_all_data()

    return {"data": rows}