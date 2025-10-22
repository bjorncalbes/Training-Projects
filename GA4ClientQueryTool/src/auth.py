"""
Authentication module for Google Analytics Data API
"""
import os
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.oauth2 import service_account


class GA4Authenticator:
    """Handles authentication for Google Analytics 4 API"""

    def __init__(self, credentials_path=None):
        """
        Initialize authenticator with service account credentials

        Args:
            credentials_path: Path to service account JSON file
        """
        self.credentials_path = credentials_path or os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
        self.client = None

    def get_client(self):
        """
        Get authenticated GA4 client

        Returns:
            BetaAnalyticsDataClient: Authenticated client
        """
        if self.client is None:
            if not self.credentials_path or not os.path.exists(self.credentials_path):
                raise FileNotFoundError(
                    f"Credentials file not found at: {self.credentials_path}. "
                    "Please set GOOGLE_APPLICATION_CREDENTIALS environment variable "
                    "or provide credentials_path."
                )

            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path
            )
            self.client = BetaAnalyticsDataClient(credentials=credentials)

        return self.client
