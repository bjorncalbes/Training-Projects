"""
Query engine for Google Analytics 4 data
"""
from datetime import datetime, timedelta
from google.analytics.data_v1beta import BetaAnalyticsDataClient
from google.analytics.data_v1beta.types import (
    DateRange,
    Dimension,
    Metric,
    RunReportRequest,
)
from typing import Dict, List


class GA4QueryEngine:
    """Handles queries to Google Analytics 4 API"""

    def __init__(self, client: BetaAnalyticsDataClient):
        """
        Initialize query engine

        Args:
            client: Authenticated GA4 client
        """
        self.client = client

    def get_traffic_data(
        self,
        property_id: str,
        start_date: str,
        end_date: str,
        metrics: List[str] = None,
        dimensions: List[str] = None
    ) -> Dict:
        """
        Get traffic data for a specific date range

        Args:
            property_id: GA4 property ID
            start_date: Start date (YYYY-MM-DD format)
            end_date: End date (YYYY-MM-DD format)
            metrics: List of metric names (default: sessions, users, pageviews)
            dimensions: List of dimension names (default: date)

        Returns:
            Dictionary with query results
        """
        if metrics is None:
            metrics = ['sessions', 'totalUsers', 'screenPageViews', 'newUsers']

        if dimensions is None:
            dimensions = ['date']

        request = RunReportRequest(
            property=f"properties/{property_id}",
            date_ranges=[DateRange(start_date=start_date, end_date=end_date)],
            metrics=[Metric(name=metric) for metric in metrics],
            dimensions=[Dimension(name=dim) for dim in dimensions],
        )

        try:
            response = self.client.run_report(request)
            return self._parse_response(response, property_id)
        except Exception as e:
            return {
                'property_id': property_id,
                'error': str(e),
                'success': False
            }

    def get_current_month_data(self, property_id: str) -> Dict:
        """
        Get data for the current month (from start of month to today)

        Args:
            property_id: GA4 property ID

        Returns:
            Dictionary with query results
        """
        today = datetime.now()
        first_day_of_month = today.replace(day=1)

        start_date = first_day_of_month.strftime('%Y-%m-%d')
        end_date = today.strftime('%Y-%m-%d')

        return self.get_traffic_data(property_id, start_date, end_date)

    def get_previous_month_data(self, property_id: str) -> Dict:
        """
        Get data for the previous month (full month)

        Args:
            property_id: GA4 property ID

        Returns:
            Dictionary with query results
        """
        today = datetime.now()
        first_day_of_current_month = today.replace(day=1)
        last_day_of_previous_month = first_day_of_current_month - timedelta(days=1)
        first_day_of_previous_month = last_day_of_previous_month.replace(day=1)

        start_date = first_day_of_previous_month.strftime('%Y-%m-%d')
        end_date = last_day_of_previous_month.strftime('%Y-%m-%d')

        return self.get_traffic_data(property_id, start_date, end_date)

    def get_last_30_days_data(self, property_id: str) -> Dict:
        """
        Get data for the last 30 days

        Args:
            property_id: GA4 property ID

        Returns:
            Dictionary with query results
        """
        today = datetime.now()
        thirty_days_ago = today - timedelta(days=30)

        start_date = thirty_days_ago.strftime('%Y-%m-%d')
        end_date = today.strftime('%Y-%m-%d')

        return self.get_traffic_data(property_id, start_date, end_date)

    def _parse_response(self, response, property_id: str) -> Dict:
        """
        Parse GA4 API response into structured data

        Args:
            response: API response
            property_id: GA4 property ID

        Returns:
            Parsed data dictionary
        """
        result = {
            'property_id': property_id,
            'success': True,
            'metrics': {},
            'rows': []
        }

        # Get totals
        if response.rows:
            # Sum all metric values across all rows
            metric_totals = {}
            for row in response.rows:
                for i, metric_value in enumerate(row.metric_values):
                    metric_name = response.metric_headers[i].name
                    if metric_name not in metric_totals:
                        metric_totals[metric_name] = 0
                    metric_totals[metric_name] += float(metric_value.value)

            result['metrics'] = metric_totals

            # Store detailed rows
            for row in response.rows:
                row_data = {}
                for i, dimension_value in enumerate(row.dimension_values):
                    dimension_name = response.dimension_headers[i].name
                    row_data[dimension_name] = dimension_value.value

                for i, metric_value in enumerate(row.metric_values):
                    metric_name = response.metric_headers[i].name
                    row_data[metric_name] = float(metric_value.value)

                result['rows'].append(row_data)
        else:
            # No data for this period
            result['metrics'] = {
                'sessions': 0,
                'totalUsers': 0,
                'screenPageViews': 0,
                'newUsers': 0
            }

        return result
