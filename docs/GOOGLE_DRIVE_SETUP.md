# Google Drive Setup Guide

This guide walks you through creating and sharing your Google Drive folder.
**Time required: ~5 minutes.**

---

## Step 1: Create the Folder in Google Drive

1. Open [Google Drive](https://drive.google.com)
2. Click **+ New** → **Folder**
3. Name it: `ContentIdeasAgent`
4. Inside that folder, create another folder: `WeeklyBrief`
   - The system will auto-create `WeekXX_YYYY` subfolders inside this

---

## Step 2: Get the Folder ID

1. Open the `WeeklyBrief` folder in Google Drive
2. Look at the URL in your browser:
   ```
   https://drive.google.com/drive/folders/1ABC2DEF3GHI4JKL5MNO6PQR
   ```
3. The part after `/folders/` is your **Folder ID**: `1ABC2DEF3GHI4JKL5MNO6PQR`

---

## Step 3: Enable Google Drive API & Create Service Account

The system uploads files using a **service account** (a robot Google account that only has access to your folder).

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project (or use an existing one) — **free**
3. Go to **APIs & Services** → **Library**
4. Search for **Google Drive API** and click **Enable**
5. Go to **APIs & Services** → **Credentials**
6. Click **+ Create Credentials** → **Service Account**
7. Give it a name (e.g., `content-ideation-uploader`)
8. Click **Done** (skip optional steps)
9. Click on the service account you just created
10. Go to the **Keys** tab → **Add Key** → **Create new key** → **JSON**
11. A JSON file downloads — this is your service account key

---

## Step 4: Save Service Account Key

1. Rename the downloaded file to `service_account.json`
2. Place it in the project root directory
3. Add to your `.env`:
   ```
   GDRIVE_FOLDER_ID=1ABC2DEF3GHI4JKL5MNO6PQR
   ```

> [!CAUTION]
> `service_account.json` is listed in `.gitignore` and will never be committed.
> Never share this file — it has access to upload to your Drive.

---

## Step 5: Share Your Folder with the Service Account

1. Open the JSON key file and find the `client_email` field — it looks like:
   ```
   content-ideation-uploader@your-project.iam.gserviceaccount.com
   ```
2. Go back to your `WeeklyBrief` folder in Google Drive
3. Click **Share** (top right)
4. Paste the service account email
5. Set permission to **Editor** (so it can upload files)
6. Click **Send**

---

## Step 6: Verify It Works

```bash
python -c "
from src.tools.drive_uploader import DriveUploader
uploader = DriveUploader()
print('Drive connected!' if uploader.test_connection() else 'Connection failed')
"
```

---

## Troubleshooting

| Issue | Solution |
|---|---|
| `insufficientPermissions` | Ensure the service account has Editor access to the folder |
| `fileNotFound` | Check the Folder ID matches the URL exactly |
| JSON key file error | Re-download the key; ensure it's the full JSON (not just the ID) |
| Drive API not enabled | Go to Cloud Console → APIs → Enable Google Drive API |
