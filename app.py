
import streamlit as st
import os
import json
from pathlib import Path
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

st.set_page_config(page_title="JOSHI CLOUD", page_icon="☁️")

st.title("☁️ JOSHI CLOUD")
st.subheader("Mobile Video Upload")

video = st.file_uploader(
    "Apni recording upload karo",
    type=["mp4", "mov", "mkv"]
)

if video:
    st.success("Video select ho gayi!")

    if st.button("Upload to Google Drive"):
        with st.spinner("Uploading..."):
            path = Path("/tmp") / video.name
            path.write_bytes(video.getbuffer())

            info = json.loads(
                os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"]
            )

            credentials = service_account.Credentials.from_service_account_info(
                info,
                scopes=["https://www.googleapis.com/auth/drive"]
            )

            drive = build("drive", "v3", credentials=credentials)

            metadata = {
                "name": video.name,
                "parents": [os.environ["DRIVE_QUEUE_FOLDER_ID"]]
            }

            media = MediaFileUpload(
                str(path),
                mimetype=video.type,
                resumable=True
            )

            result = drive.files().create(
                body=metadata,
                media_body=media,
                fields="id,name"
            ).execute()

            path.unlink(missing_ok=True)

        st.success("Video Google Drive mein upload ho gayi!")
        st.write("File:", result["name"])
