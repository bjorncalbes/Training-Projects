"""
Data comparison module for analyzing GA4 metrics
"""
from typing import Dict, List
import pandas as pd
from tabulate import tabulate


class GA4Comparator:
    """Compares GA4 data across time periods and clients"""

    @staticmethod
    def compare_month_over_month(current_data: Dict, previous_data: Dict) -> Dict:
        """
        Compare current month data with previous month

        Args:
            current_data: Current month metrics
            previous_data: Previous month metrics

        Returns:
            Comparison results with changes and percentages
        """
        comparison = {
            'current': current_data.get('metrics', {}),
            'previous': previous_data.get('metrics', {}),
            'changes': {},
            'percent_changes': {},
            'trend': {}
        }

        for metric in comparison['current'].keys():
            current_value = comparison['current'].get(metric, 0)
            previous_value = comparison['previous'].get(metric, 0)

            change = current_value - previous_value
            comparison['changes'][metric] = change

            if previous_value > 0:
                percent_change = (change / previous_value) * 100
                comparison['percent_changes'][metric] = percent_change

                if percent_change > 5:
                    comparison['trend'][metric] = 'UP'
                elif percent_change < -5:
                    comparison['trend'][metric] = 'DOWN'
                else:
                    comparison['trend'][metric] = 'STABLE'
            else:
                comparison['percent_changes'][metric] = 0 if current_value == 0 else 100
                comparison['trend'][metric] = 'NEW' if current_value > 0 else 'NO_DATA'

        return comparison

    @staticmethod
    def analyze_all_clients(clients_data: List[Dict]) -> pd.DataFrame:
        """
        Analyze data from all clients and create comparison table

        Args:
            clients_data: List of dictionaries with client comparison data

        Returns:
            Pandas DataFrame with analysis
        """
        rows = []

        for client_data in clients_data:
            client_name = client_data['client_name']
            comparison = client_data['comparison']

            if not comparison['current']:
                rows.append({
                    'Client': client_name,
                    'Current Sessions': 0,
                    'Previous Sessions': 0,
                    'Change': 0,
                    'Change %': 0,
                    'Trend': 'NO_DATA',
                    'Current Users': 0,
                    'Previous Users': 0,
                    'User Change %': 0
                })
                continue

            current_sessions = int(comparison['current'].get('sessions', 0))
            previous_sessions = int(comparison['previous'].get('sessions', 0))
            session_change = comparison['changes'].get('sessions', 0)
            session_change_pct = comparison['percent_changes'].get('sessions', 0)
            trend = comparison['trend'].get('sessions', 'NO_DATA')

            current_users = int(comparison['current'].get('totalUsers', 0))
            previous_users = int(comparison['previous'].get('totalUsers', 0))
            user_change_pct = comparison['percent_changes'].get('totalUsers', 0)

            rows.append({
                'Client': client_name,
                'Current Sessions': current_sessions,
                'Previous Sessions': previous_sessions,
                'Change': int(session_change),
                'Change %': round(session_change_pct, 2),
                'Trend': trend,
                'Current Users': current_users,
                'Previous Users': previous_users,
                'User Change %': round(user_change_pct, 2)
            })

        return pd.DataFrame(rows)

    @staticmethod
    def get_declining_clients(df: pd.DataFrame, threshold: float = -5.0) -> pd.DataFrame:
        """
        Filter clients with declining traffic

        Args:
            df: DataFrame with client analysis
            threshold: Minimum percent change to consider as decline (negative value)

        Returns:
            Filtered DataFrame with only declining clients
        """
        return df[df['Change %'] < threshold].sort_values('Change %')

    @staticmethod
    def format_comparison_table(df: pd.DataFrame) -> str:
        """
        Format comparison data as a nice table

        Args:
            df: DataFrame to format

        Returns:
            Formatted table string
        """
        return tabulate(df, headers='keys', tablefmt='grid', showindex=False)

    @staticmethod
    def format_single_client_report(
        client_name: str,
        comparison: Dict,
        property_id: str
    ) -> str:
        """
        Format a detailed report for a single client

        Args:
            client_name: Name of the client
            comparison: Comparison data
            property_id: GA4 property ID

        Returns:
            Formatted report string
        """
        report = []
        report.append(f"\n{'='*80}")
        report.append(f"CLIENT REPORT: {client_name}")
        report.append(f"Property ID: {property_id}")
        report.append(f"{'='*80}\n")

        metrics_table = []
        for metric in comparison['current'].keys():
            current = int(comparison['current'][metric])
            previous = int(comparison['previous'][metric])
            change = int(comparison['changes'][metric])
            change_pct = round(comparison['percent_changes'][metric], 2)
            trend = comparison['trend'][metric]

            # Add trend indicator
            if trend == 'UP':
                indicator = '↑'
            elif trend == 'DOWN':
                indicator = '↓'
            elif trend == 'STABLE':
                indicator = '→'
            else:
                indicator = '?'

            metrics_table.append({
                'Metric': metric.replace('total', '').replace('screen', '').replace('page', ''),
                'Current': f"{current:,}",
                'Previous': f"{previous:,}",
                'Change': f"{change:+,}",
                'Change %': f"{change_pct:+.2f}%",
                'Trend': f"{indicator} {trend}"
            })

        report.append(tabulate(metrics_table, headers='keys', tablefmt='grid'))
        report.append("")

        return '\n'.join(report)
