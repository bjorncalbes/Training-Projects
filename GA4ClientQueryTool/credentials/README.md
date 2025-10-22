# Credentials Directory

This directory should contain your Google Cloud service account JSON key file.

## Required File

- `service-account.json` - Your Google Cloud service account credentials

## How to Get the File

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to "APIs & Services" > "Credentials"
3. Click on your service account (or create one)
4. Go to "Keys" tab
5. Click "Add Key" > "Create New Key"
6. Select "JSON" format
7. Download and save as `service-account.json` in this directory

## Security

⚠️ **IMPORTANT**: This file contains sensitive credentials and should NEVER be committed to version control.

The `.gitignore` file is configured to exclude this entire directory.

## Verification

After placing your service account file here, verify it with:

```bash
ls -la service-account.json
```

You should see a JSON file with content like:
```json
{
  "type": "service_account",
  "project_id": "your-project",
  "private_key_id": "...",
  "private_key": "...",
  "client_email": "your-service@project.iam.gserviceaccount.com",
  ...
}
```

The `client_email` value is what you'll add to your GA4 properties for access.
