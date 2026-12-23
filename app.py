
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
MAX_SIZE = 1024 * 1024 * 1024

st.title("☁️ JOSHI CLOUD")
st.subheader("Personal AI Video to Shorts Studio")

st.info("Upload limit target: 1 GB. Hosting limits also apply.")

uploaded = st.file_uploader(
    "Upload your recording (MP4, MOV, MKV)",
    type=["mp4", "mov", "mkv"],
    key="video_upload"
)

if uploaded:
    st.write("File:", uploaded.name)
    st.write("Size:", round(uploaded.size / (1024 * 1024), 2), "MB")

    if uploaded.size > MAX_SIZE:
        st.error("Maximum upload size is 1 GB.")

    elif st.button("SAVE / REPLACE VIDEO"):
        with st.spinner("Saving your video..."):
            temp = SOURCE / "new_upload.tmp"

            try:
                with open(temp, "wb") as f:
                    while True:
                        chunk = uploaded.read(8 * 1024 * 1024)
                        if not chunk:
                            break
                        f.write(chunk)

                os.replace(temp, VIDEO)

                for file in OUTPUT.glob("*.mp4"):
                    file.unlink()

                st.success("Video saved successfully!")

            except Exception as e:
                if temp.exists():
                    temp.unlink()
                st.error(f"Upload failed: {e}")

if VIDEO.exists():
    st.success("Current video is ready.")
    st.write(
        "Video size:",
        round(VIDEO.stat().st_size / (1024 * 1024), 2),
        "MB"
    )

    st.divider()
    st.subheader("🎬 Shorts Generator")

    lengths = [10, 20, 30, 40, 60]

    st.write("The generator will create one Short of each length.")

    if st.button("GENERATE ALL 5 SHORTS"):
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            st.error("FFmpeg and FFprobe must be installed.")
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

                duration = float(
                    json.loads(probe.stdout)["format"]["duration"]
                )

                for old in OUTPUT.glob("*.mp4"):
                    old.unlink()

                created = 0
                skipped = []

                for i, clip_length in enumerate(lengths):
                    if duration < clip_length:
                        skipped.append(clip_length)
                        progress.progress((i + 1) / len(lengths))
                        continue

                    available = duration - clip_length
                    start = available * i / max(1, len(lengths) - 1)

                    status.write(
                        f"Creating {clip_length}-second Short..."
                    )

                    output = OUTPUT / f"JOSHI_SHORT_{clip_length}SEC.mp4"

                    command = [
                        "ffmpeg", "-y",
                        "-ss", str(start),
                        "-i", str(VIDEO),
                        "-t", str(clip_length),
                        "-vf",
                        "scale=1080:1920:force_original_aspect_ratio=decrease,"
                        "pad=1080:1920:(ow-iw)/2:(oh-ih)/2",
                        "-c:v", "libx264",
                        "-preset", "ultrafast",
                        "-crf", "23",
                        "-c:a", "aac",
                        "-movflags", "+faststart",
                        str(output)
                    ]

                    subprocess.run(
                        command,
                        capture_output=True,
                        text=True,
                        check=True
                    )

                    created += 1
                    progress.progress((i + 1) / len(lengths))

                status.success(f"{created} Shorts created!")

                if skipped:
                    st.warning(
                        "Video too short for these lengths: "
                        + ", ".join(map(str, skipped))
                        + " seconds."
                    )

            except subprocess.CalledProcessError as e:
                st.error("Video processing failed.")
                st.code(e.stderr[-3000:] if e.stderr else str(e))

            except Exception as e:
                st.error(f"Error: {e}")

    st.divider()
    st.subheader("📱 Your Generated Shorts")

    shorts = sorted(OUTPUT.glob("*.mp4"))

    if shorts:
        for short in shorts:
            st.write("🎬", short.name)

            with open(short, "rb") as f:
                data = f.read()

            st.download_button(
                "Download " + short.name,
                data=data,
                file_name=short.name,
                mime="video/mp4",
                key=short.name
            )
    else:
        st.info("No Shorts generated yet.")

else:
    st.warning("Please upload and save a video first.")

st.caption("JOSHI CLOUD | JOSHI DEVELOPER")
