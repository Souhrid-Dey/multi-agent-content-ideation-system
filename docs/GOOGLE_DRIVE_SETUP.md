# Google Drive Setup Guide

This guide walks you through connecting your Google Drive folder using **OAuth 2.0 Desktop App** (works on all Google accounts, including organizations where `iam.disableServiceAccountKeyCreation` is enforced).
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
3. Copy the part after `/folders/` (`1ABC2DEF3GHI4JKL5MNO6PQR`) and set it in `.env`:
   ```env
   GDRIVE_FOLDER_ID=1ABC2DEF3GHI4JKL5MNO6PQR
   ```

---

## Step 3: Enable Google Drive API & Create OAuth Client ID

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Select or create a project (**free**)
3. Go to **APIs & Services** → **Library** → search **Google Drive API** → **Enable**
4. Go to **APIs & Services** → **OAuth consent screen**:
   - Choose **External** (or **Internal** if using your Workspace org)
   - Fill in App name (e.g., `Content Ideation System`), User support email, and Developer contact email
   - Save and continue through Scopes
   - Under **Test users**, add your own Gmail/Google email address
5. Go to **APIs & Services** → **Credentials**
6. Click **+ Create Credentials** → **OAuth client ID**
7. Application type: **Desktop app** → Name: `Content Ideation Desktop` → **Create**
8. Click **Download JSON**

---

## Step 4: Save Credentials Locally

1. Rename the downloaded JSON file to `credentials.json`
2. Place it in the project root directory (`multi-agent-content-ideation-system/credentials.json`)

> [!CAUTION]
> Both `credentials.json` and the generated `token.json` are listed in `.gitignore` and will never be committed.

---

## Step 5: Authorize & Verify (One-Time Browser Sign-In)

Run this once — it opens your browser to sign in and saves `token.json` for automatic future runs:

```powershell
.\.venv\Scripts\python.exe -c "from src.tools.drive_uploader import DriveUploader; print('Drive connected!' if DriveUploader().test_connection() else 'Connection failed')"
```

---

## Troubleshooting

| Issue | Solution |
|---|---|
| `Access blocked: app has not completed verification` | Make sure you added your email under **Test users** on the OAuth consent screen |
| `fileNotFound` | Check `GDRIVE_FOLDER_ID` in `.env` matches the URL of `WeeklyBrief` |
| `Drive API has not been used` | Enable **Google Drive API** in Cloud Console → APIs & Services → Library |
