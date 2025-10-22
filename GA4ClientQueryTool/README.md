# GA4 Client Query Tool

A Python-based tool to query multiple Google Analytics 4 (GA4) client accounts, compare metrics month-over-month, and identify traffic trends across all your clients.

## Features

- **Multi-Client Querying**: Query all client GA4 properties in one command
- **Month-over-Month Comparison**: Automatically compare current month vs previous month traffic
- **Trend Analysis**: Identify clients with declining, stable, or growing traffic
- **Specific Client Queries**: Query individual clients by name or property ID
- **Flexible Time Periods**: View current month, previous month, or last 30 days data
- **Beautiful CLI Output**: Formatted tables with trend indicators and percentage changes

## Prerequisites

- Python 3.8 or higher
- Google Cloud Platform account with GA4 API access
- Service account with GA4 read permissions
- Access to client GA4 properties

## Setup

### 1. Install Dependencies

```bash
cd GA4ClientQueryTool
pip install -r requirements.txt
```

### 2. Google Cloud Setup

1. **Create a Google Cloud Project** (if you don't have one)
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select an existing one

2. **Enable Google Analytics Data API**
   - In the Cloud Console, navigate to "APIs & Services" > "Library"
   - Search for "Google Analytics Data API"
   - Click "Enable"

3. **Create a Service Account**
   - Navigate to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "Service Account"
   - Fill in the service account details
   - Grant appropriate roles (at minimum: "Viewer")
   - Click "Done"

4. **Generate Service Account Key**
   - Click on the created service account
   - Go to "Keys" tab
   - Click "Add Key" > "Create New Key"
   - Select "JSON" format
   - Download the JSON key file

5. **Grant GA4 Access to Service Account**
   - For each GA4 property you want to query:
     - Go to GA4 Admin panel
     - Navigate to "Property Access Management"
     - Click "Add users"
     - Add your service account email (looks like: `your-service@project.iam.gserviceaccount.com`)
     - Grant "Viewer" role
     - Click "Add"

### 3. Configure the Tool

1. **Place Service Account Key**
   ```bash
   cp /path/to/your-service-account-key.json credentials/service-account.json
   ```

2. **Create Environment File**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and set:
   ```
   GOOGLE_APPLICATION_CREDENTIALS=./credentials/service-account.json
   LOG_LEVEL=INFO
   ```

3. **Configure Client Accounts**
   ```bash
   cp config/clients.json.example config/clients.json
   ```

   Edit `config/clients.json` and add your client GA4 properties:
   ```json
   {
     "clients": [
       {
         "name": "Client A - Main Website",
         "property_id": "123456789",
         "description": "Primary website for Client A"
       },
       {
         "name": "Client B - E-commerce",
         "property_id": "987654321",
         "description": "E-commerce platform for Client B"
       }
     ]
   }
   ```

   **How to find GA4 Property ID:**
   - Go to GA4 Admin panel
   - Under "Property" column, click "Property Settings"
   - Look for "Property ID" (a 9-digit number)

## Usage

Navigate to the `src` directory to run commands:

```bash
cd src
```

### List All Configured Clients

```bash
python main.py list
```

### Query All Clients (Month-over-Month Comparison)

```bash
python main.py all
```

This will:
- Query all configured client accounts
- Compare current month vs previous month
- Show a comparison table with metrics and trends

### Show Only Declining Clients

```bash
python main.py all --show-declining
```

Optionally set a custom threshold:

```bash
python main.py all --show-declining --threshold -10.0
```

### Query Specific Client

**By client name:**
```bash
python main.py query --name "Client A"
```

**By property ID:**
```bash
python main.py query --property-id "123456789"
```

**Different time periods:**
```bash
# Current month data
python main.py query --name "Client A" --period current

# Previous month data
python main.py query --name "Client A" --period previous

# Last 30 days
python main.py query --name "Client A" --period last30

# Month-over-month comparison (default)
python main.py query --name "Client A" --period compare
```

## Output Examples

### All Clients Overview

```
📊 MONTH-OVER-MONTH COMPARISON REPORT
Current Month: October 2025
================================================================================

+---------------------------+------------------+-------------------+--------+----------+--------+---------------+-----------------+--------------+
| Client                    | Current Sessions | Previous Sessions | Change | Change % | Trend  | Current Users | Previous Users  | User Change% |
+===========================+==================+===================+========+==========+========+===============+=================+==============+
| Client A - Main Website   |           12,450 |            11,200 | +1,250 |   +11.16 | UP     |         8,340 |           7,650 |       +9.02  |
+---------------------------+------------------+-------------------+--------+----------+--------+---------------+-----------------+--------------+
| Client B - E-commerce     |            8,920 |            10,150 | -1,230 |   -12.12 | DOWN   |         6,120 |           7,200 |      -15.00  |
+---------------------------+------------------+-------------------+--------+----------+--------+---------------+-----------------+--------------+
```

### Specific Client Report

```
================================================================================
CLIENT REPORT: Client A - Main Website
Property ID: 123456789
================================================================================

+------------------+---------+----------+--------+----------+-----------+
| Metric           | Current | Previous | Change | Change % | Trend     |
+==================+=========+==========+========+==========+===========+
| sessions         | 12,450  | 11,200   | +1,250 | +11.16%  | ↑ UP      |
+------------------+---------+----------+--------+----------+-----------+
| Users            | 8,340   | 7,650    | +690   | +9.02%   | ↑ UP      |
+------------------+---------+----------+--------+----------+-----------+
| PageViews        | 45,230  | 41,300   | +3,930 | +9.51%   | ↑ UP      |
+------------------+---------+----------+--------+----------+-----------+
| newUsers         | 2,150   | 1,980    | +170   | +8.59%   | ↑ UP      |
+------------------+---------+----------+--------+----------+-----------+
```

## Metrics Explained

The tool tracks these key GA4 metrics:

- **Sessions**: Number of sessions that began on your site
- **Total Users**: Total number of unique users
- **Screen Page Views**: Total number of page/screen views
- **New Users**: Number of first-time users

## Trend Indicators

- **UP** (↑): Traffic increased by more than 5%
- **DOWN** (↓): Traffic decreased by more than 5%
- **STABLE** (→): Traffic change is within ±5%
- **NEW**: No previous data available
- **NO_DATA**: No data available for either period

## Troubleshooting

### "Credentials file not found"
- Ensure service account JSON is placed in `credentials/service-account.json`
- Check that `.env` file points to the correct path

### "Permission denied" errors
- Verify the service account email has been added to each GA4 property
- Ensure the service account has at least "Viewer" role
- Wait a few minutes after adding permissions for them to propagate

### "Property not found" errors
- Double-check the property ID in `config/clients.json`
- Ensure the property ID is a 9-digit number (not the measurement ID starting with "G-")

### "No data" results
- Verify the GA4 property is actively collecting data
- Check if the date range has data (current month might be very recent)
- Ensure data is not being filtered in GA4 settings

## Advanced Usage

### Custom Configuration File

Use a different configuration file:

```bash
python main.py all --config /path/to/custom/config.json
```

### Automation

You can schedule this tool to run automatically using cron:

```bash
# Run daily at 9 AM and email results
0 9 * * * cd /path/to/GA4ClientQueryTool/src && python main.py all --show-declining | mail -s "GA4 Daily Report" your@email.com
```

## Project Structure

```
GA4ClientQueryTool/
├── src/
│   ├── main.py              # CLI interface
│   ├── auth.py              # GA4 authentication
│   ├── client_manager.py    # Client configuration management
│   ├── query_engine.py      # GA4 API querying
│   └── comparator.py        # Data comparison and analysis
├── config/
│   ├── clients.json         # Your client configurations
│   └── clients.json.example # Example configuration
├── credentials/
│   └── service-account.json # Google service account key (gitignored)
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables (gitignored)
├── .env.example            # Example environment file
└── README.md               # This file
```

## Security Notes

- **Never commit** your `credentials/service-account.json` file
- **Never commit** your `.env` file
- **Never commit** your actual `config/clients.json` if it contains sensitive data
- The `.gitignore` is configured to exclude these files
- Restrict service account permissions to read-only (Viewer role)

## Contributing

This is a training project. Feel free to extend it with:
- Additional metrics (bounce rate, conversion rate, etc.)
- Custom date range queries
- Export to CSV/Excel
- Email notifications for declining traffic
- Dashboard visualization
- Multi-threading for faster queries

## License

MIT License - feel free to use and modify for your needs.

## Support

For issues with:
- **Google Analytics API**: Check [official documentation](https://developers.google.com/analytics/devguides/reporting/data/v1)
- **Service Account Setup**: Review [Google Cloud IAM docs](https://cloud.google.com/iam/docs/service-accounts)
- **This Tool**: Open an issue or modify the code to fit your needs
