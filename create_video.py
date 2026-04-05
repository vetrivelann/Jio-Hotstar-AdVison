import os
from moviepy.editor import VideoFileClip

def extract_video_chunks(video_path, intervals, match_id, output_folder="chunks"):
    paths = []

    base_folder = f"{output_folder}/match_{match_id}"
    os.makedirs(base_folder, exist_ok=True)

    clip = VideoFileClip(video_path)

    for brand, start, end, _ in intervals:

        if end <= start:
            end = start + 2

        brand_folder = os.path.join(base_folder, brand)
        os.makedirs(brand_folder, exist_ok=True)

        filename = f"{brand}_{start}_{end}.mp4"
        filepath = os.path.join(brand_folder, filename)

        subclip = clip.subclip(start, end)
        subclip.write_videofile(filepath, codec="libx264", audio=False)

        # 🔥 S3 simulated path
        s3_path = f"s3://jio-hotstar/{brand}/match_{match_id}/{filename}"
        paths.append(s3_path)

    clip.close()
    return paths