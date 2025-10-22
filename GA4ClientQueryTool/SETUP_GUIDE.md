# Quick Setup Guide

## Step-by-Step Setup (5 minutes)

### 1. Install Python Dependencies

```bash
cd GA4ClientQueryTool
pip install -r requirements.txt
```

### 2. Google Cloud Platform Setup

#### A. Create/Select a Google Cloud Project
1. Go to https://console.cloud.google.com/
2. Create a new project or select existing one
3. Note your project ID

#### B. Enable Google Analytics Data API
1. In Cloud Console, click "APIs & Services" > "Library"
2. Search for "Google Analytics Data API"
3. Click "Enable"

#### C. Create Service Account
1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "Service Account"
3. Enter name: `ga4-client-query-tool`
4. Click "Create and Continue"
5. Skip optional steps and click "Done"

#### D. Download Service Account Key
1. Click on the service account you just created
2. Go to "Keys" tab
3. Click "Add Key" > "Create New Key"
4. Select "JSON" and click "Create"
5. Save the downloaded JSON file

### 3. Configure the Tool

#### A. Add Service Account Credentials
```bash
# Move the downloaded JSON file
mv ~/Downloads/your-project-*.json credentials/service-account.json
```

#### B. Create .env File
```bash
cp .env.example .env
```

The default settings should work, but verify:
```
GOOGLE_APPLICATION_CREDENTIALS=./credentials/service-account.json
```

#### C. Configure Your GA4 Properties

1. Copy the example config:
```bash
cp config/clients.json.example config/clients.json
```

2. Edit `config/clients.json` and replace with your actual GA4 properties:

```json
{
  "clients": [
    {
      "name": "Your Client Name",
      "property_id": "YOUR_PROPERTY_ID",
      "description": "Description of this property"
    }
  ]
}
```

**Finding your GA4 Property ID:**
- Go to Google Analytics 4
- Click Admin (bottom left)
- Under "Property" column, click "Property Settings"
- Copy the "Property ID" (9-digit number like "123456789")

### 4. Grant Access to Service Account

For EACH GA4 property you want to query:

1. Go to GA4 Admin panel
2. Click "Property Access Management" (under Property column)
3. Click the "+" button (top right)
4. Add your service account email
   - It looks like: `ga4-client-query-tool@your-project.iam.gserviceaccount.com`
   - You can find it in the downloaded JSON file under "client_email"
5. Select role: **Viewer**
6. Uncheck "Notify new users by email"
7. Click "Add"

**Important:** Wait 1-2 minutes after adding permissions before running queries.

### 5. Test the Tool

```bash
cd src

# List your configured clients
python main.py list

# Query all clients
python main.py all
```

## Common Issues

### Issue: "Credentials file not found"
**Solution:** Ensure the JSON file is in `credentials/service-account.json`

### Issue: "Permission denied" or "403 Forbidden"
**Solution:**
- Verify service account email is added to GA4 property
- Ensure "Viewer" role is granted
- Wait 2-3 minutes for permissions to propagate

### Issue: "Property not found"
**Solution:**
- Verify the property ID is correct (9-digit number)
- Don't use the Measurement ID (starts with "G-")

### Issue: "No data" results
**Solution:**
- Verify GA4 is collecting data (check in GA4 UI)
- Current month might have very little data if it just started
- Try querying last 30 days: `python main.py query --name "Your Client" --period last30`

## Next Steps

Once everything is working:

1. **Add more clients** to `config/clients.json`
2. **Schedule automated reports** using cron
3. **Customize metrics** in `src/query_engine.py`
4. **Export data** to CSV for further analysis

## Quick Reference Commands

```bash
# List all clients
python main.py list

# Query all clients with comparison
python main.py all

# Show only declining traffic
python main.py all --show-declining

# Query specific client
python main.py query --name "Client Name"

# Query with different time period
python main.py query --name "Client Name" --period last30
```

## Getting Help

- Check the main README.md for detailed documentation
- Review Google Analytics Data API docs: https://developers.google.com/analytics/devguides/reporting/data/v1
- Verify service account setup: https://cloud.google.com/iam/docs/service-accounts
