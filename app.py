
import streamlit as st
import subprocess
import shutil
import os
import json
from pathlib import Path

st.set_page_config(
    page_title="JOSHI CLOUD",
    page_icon="☁️",
    layout="centered"
)

BASE = Path("/tmp/JOSHI_CLOUD")
SOURCE = BASE / "Uploads"
OUTPUT = BASE / "Shorts"

SOURCE.mkdir(parents=True, exist_ok=True)
OUTPUT.mkdir(parents=True, exist_ok=True)

VIDEO = SOURCE / "current_video.mp4"

st.title("☁️ JOSHI CLOUD")
st.subheader("Personal Video to Shorts Studio")

st.write("Upload your recording and create 3 vertical Shorts.")

st.info("Current storage: Temporary. Files may be lost when the app restarts.")

uploaded = st.file_uploader(
    "Select your video",
    type=["mp4", "mov", "mkv"],
    key="video_upload"
)

if uploaded:
    st.write("Selected:", uploaded.name)
    st.write("Size:", round(uploaded.size / (1024 * 1024), 2), "MB")

    if st.button("SAVE / REPLACE VIDEO"):
        with st.spinner("Saving video..."):
            temp = SOURCE / "new_upload.tmp"

            with open(temp, "wb") as f:
                f.write(uploaded.getbuffer())

            os.replace(temp, VIDEO)

            for file in OUTPUT.glob("*.mp4"):
                file.unlink()

        st.success("Video saved successfully!")

if VIDEO.exists():
    st.success("Your current video is saved in this app session.")
    st.write("File size:", round(VIDEO.stat().st_size / (1024*1024), 2), "MB")

    if st.button("GENERATE 3 SHORTS"):
        if not shutil.which("ffmpeg"):
            st.error("FFmpeg is not installed on the server.")
        else:
            progress = st.progress(0)
            status = st.empty()

            try:
                probe = subprocess.run(
                    [
                        "ffprobe", "-v", "error",
                        "-show_entries", "format=duration",
                        "-of", "json", str(VIDEO)
                    ],
                    capture_output=True,
                    text=True,
                    check=True
                )

                duration = float(json.loads(probe.stdout)["format"]["duration"])
                clip_length = 40

                if duration < 3 * clip_length:
                    st.error("Video is too short for 3 separate 40-second clips.")
                else:
                    # Three evenly spaced clips from the recording.
                    starts = [
                        0,
                        max(0, (duration - clip_length) / 2),
                        max(0, duration - clip_length)
                    ]

                    for i, start in enumerate(starts):
                        status.write(f"Creating Short {i+1}/3...")

                        output = OUTPUT / f"JOSHI_SHORT_{i+1}.mp4"

                        subprocess.run(
                            [
                                "ffmpeg", "-y",
                                "-ss", str(start),
                                "-i", str(VIDEO),
                                "-t", str(clip_length),
                                "-vf",
                                "scale=1080:1920:force_original_aspect_ratio=decrease,"
                                "pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
                                "-c:v", "libx264",
                                "-preset", "ultrafast",
                                "-c:a", "aac",
                                str(output)
                            ],
                            capture_output=True,
                            check=True
                        )

                        progress.progress((i + 1) / 3)

                    status.success("All 3 Shorts are ready!")

            except Exception as e:
                st.error("Processing failed: " + str(e))

    st.divider()
    st.subheader("Generated Shorts")

    for short in sorted(OUTPUT.glob("*.mp4")):
        with open(short, "rb") as f:
            data = f.read()

        st.download_button(
            label="Download " + short.name,
            data=data,
            file_name=short.name,
            mime="video/mp4",
            key=short.name
        )

else:
    st.warning("No video saved yet. Upload a video above.")

st.caption("JOSHI CLOUD | JOSHI DEVELOPER")
