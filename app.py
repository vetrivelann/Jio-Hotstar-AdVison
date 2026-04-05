import streamlit as st
import pandas as pd
from utils import extract_frames
from processing import process_frame, aggregate_detections
from database import insert_data, fetch_all_data, clear_table, insert_match
from report_generator import generate_pdf_report
from create_video import extract_video_chunks

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Jio Hotstar AdVision Dashboard",
    layout="wide"
)

st.title("📊 Jio Hotstar AdVision Dashboard")

# ---------------- VIDEO UPLOAD ----------------
st.subheader("📤 Upload Cricket Video")

uploaded_file = st.file_uploader("Upload a video", type=["mp4"])

if "video_path" not in st.session_state:
    st.session_state["video_path"] = "data/uploads/sample.mp4"

if uploaded_file is not None:
    save_path = "data/uploads/uploaded_video.mp4"

    with open(save_path, "wb") as f:
        f.write(uploaded_file.read())

    st.session_state["video_path"] = save_path
    st.success("Video uploaded successfully!")

video_path = st.session_state["video_path"]

# Show video
if video_path:
    st.video(video_path)

# ---------------- MATCH METADATA ----------------
st.subheader("🏏 Match Details")

col1, col2, col3 = st.columns(3)

with col1:
    team1 = st.text_input("Team 1")
with col2:
    team2 = st.text_input("Team 2")
with col3:
    venue = st.text_input("Venue")

if team1 and team2 and venue:
    st.session_state["match_info"] = {
        "team1": team1,
        "team2": team2,
        "venue": venue
    }

# ---------------- DISPLAY MATCH INFO ----------------
if "match_info" in st.session_state:
    info = st.session_state["match_info"]

    st.subheader("📌 Match Information")
    st.info(f"{info['team1']} vs {info['team2']} | Venue: {info['venue']}")

# ---------------- INITIALIZE ----------------
frame_folder = "data/frames"

if "events" not in st.session_state:
    st.session_state["events"] = []

# ---------------- BUTTONS ----------------
st.divider()

col1, col2 = st.columns(2)

with col1:
    if st.button("▶ Run Brand & Event Detection"):
        clear_table()
        st.session_state["events"] = []

        # 🔥 CREATE MATCH ENTRY
        if "match_info" in st.session_state:
            info = st.session_state["match_info"]
            match_id = insert_match(info["team1"], info["team2"], info["venue"])
        else:
            match_id = None

        frames = extract_frames(video_path, frame_folder)
        all_detections = []

        for frame_path, time_sec in frames:
            dets = process_frame(frame_path, time_sec)
            all_detections.extend(dets)

        brand_detections = [d for d in all_detections if d["type"] == "brand"]
        event_detections = [d for d in all_detections if d["type"] == "event"]

        st.session_state["events"] = event_detections

        brand_format = [
            {
                "brand": d["name"],
                "time": d["time"],
                "placement": d.get("placement", "unknown")
            }
            for d in brand_detections
        ]

        aggregated = aggregate_detections(brand_format)

        # Debug
        st.subheader("🔍 Debug Output")
        st.write(aggregated)

        # 🔥 EXTRACT VIDEO CHUNKS FIRST
        try:
            chunk_paths = extract_video_chunks(
                video_path,
                [
                    (
                        item['brand'],
                        item['start_time'],
                        item['end_time'],
                        item['duration']
                    )
                    for item in aggregated
                ],
                match_id
            )
            st.success("🎬 Video chunks extracted!")
        except Exception as e:
            st.error(f"Video error: {e}")
            chunk_paths = [None] * len(aggregated)

        # 🔥 STORE IN DB WITH match_id + chunk_path
        for item, path in zip(aggregated, chunk_paths):
            insert_data(
                item['brand'],
                item['start_time'],
                item['end_time'],
                item['duration'],
                item.get("placement", "unknown"),
                match_id,
                path
            )

        st.success("Detection Completed ✅")

with col2:
    if st.button("🗑 Clear Database"):
        clear_table()
        st.session_state["events"] = []
        st.warning("Database Cleared")

# ---------------- FETCH DATA ----------------
rows = fetch_all_data()

if rows:
    try:
        df = pd.DataFrame(rows, columns=["Brand", "Start Time", "End Time", "Duration", "Placement"])
    except:
        df = pd.DataFrame(rows, columns=["Brand", "Start Time", "End Time", "Duration"])

    st.divider()

    # Metrics
    total_duration = df["Duration"].sum()
    total_brands = df["Brand"].nunique()

    col1, col2 = st.columns(2)
    col1.metric("Total Duration", total_duration)
    col2.metric("Total Brands", total_brands)

    st.divider()

    st.subheader("📈 Brand Visibility Data")
    st.dataframe(df, use_container_width=True)

    summary = df.groupby("Brand")["Duration"].sum().reset_index()
    st.bar_chart(summary.set_index("Brand"))

else:
    st.warning("No data found")

# ---------------- EVENTS ----------------
if st.session_state["events"]:
    st.divider()
    st.subheader("🏏 Events")

    event_df = pd.DataFrame(st.session_state["events"])
    st.dataframe(event_df)

# ---------------- CHATBOT ----------------
st.divider()
st.subheader("🤖 Ask Questions")

user_query = st.text_input("Ask about brand visibility")

if user_query:
    from chatbot import answer_query
    response = answer_query(user_query)
    st.success(response)