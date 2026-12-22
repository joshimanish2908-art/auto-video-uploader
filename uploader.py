import json
import os
from datetime import datetime, timezone
from google.oauth2 import service_account
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/drive",
    "https://www.googleapis.com/auth/spreadsheets",
]

def get_google_clients():
    sa_info = json.loads(os.environ["GOOGLE_SERVICE_ACCOUNT_JSON"])
    creds = service_account.Credentials.from_service_account_info(sa_info, scopes=SCOPES)
    drive = build("drive", "v3", credentials=creds)
    sheets = build("sheets", "v4", credentials=creds)
    return drive, sheets

def get_oldest_video(drive, folder_id):
    query = f"'{folder_id}' in parents and mimeType contains 'video/' and trashed = false"
    res = drive.files().list(
        q=query,
        orderBy="createdTime asc",
        pageSize=1,
        fields="files(id, name, createdTime)"
    ).execute()
    files = res.get("files", [])
    return files[0] if files else None

def log_to_sheet(sheets, sheet_id, row):
    sheets.spreadsheets().values().append(
        spreadsheetId=sheet_id,
        range="A:I",
        valueInputOption="USER_ENTERED",
        body={"values": [row]}
    ).execute()

def main():
    drive, sheets = get_google_clients()
    video = get_oldest_video(drive, os.environ["DRIVE_QUEUE_FOLDER_ID"])
    if not video:
        print("Queue mein koi video nahi mili.")
        return
    print("Picked video:", video["name"], video["id"])
    now = datetime.now(timezone.utc).isoformat()
    log_to_sheet(sheets, os.environ["SHEET_ID"], [
        video["id"],
        video["name"],
        video["createdTime"],
        video["name"],
