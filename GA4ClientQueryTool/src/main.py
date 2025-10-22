#!/usr/bin/env python3
"""
GA4 Client Query Tool - Main CLI Interface
Query multiple GA4 client accounts and compare metrics
"""
import argparse
import sys
import os
from datetime import datetime
from dotenv import load_dotenv

from auth import GA4Authenticator
from client_manager import ClientManager
from query_engine import GA4QueryEngine
from comparator import GA4Comparator


def query_all_clients(args):
    """Query all client GA4 accounts and compare month-over-month"""
    print("\n🔍 Querying all client GA4 accounts...")
    print("=" * 80)

    # Load environment variables
    load_dotenv()

    # Initialize components
    auth = GA4Authenticator()
    client_manager = ClientManager(args.config)
    ga4_client = auth.get_client()
    query_engine = GA4QueryEngine(ga4_client)

    # Get all clients
    clients = client_manager.get_all_clients()
    print(f"📊 Found {len(clients)} client accounts\n")

    # Query each client
    clients_data = []
    for i, client in enumerate(clients, 1):
        print(f"[{i}/{len(clients)}] Querying: {client['name']}...")

        # Get current and previous month data
        current_data = query_engine.get_current_month_data(client['property_id'])
        previous_data = query_engine.get_previous_month_data(client['property_id'])

        # Compare data
        if current_data.get('success') and previous_data.get('success'):
            comparison = GA4Comparator.compare_month_over_month(current_data, previous_data)
            clients_data.append({
                'client_name': client['name'],
                'property_id': client['property_id'],
                'comparison': comparison
            })
            print(f"   ✓ Success")
        else:
            error_msg = current_data.get('error') or previous_data.get('error')
            print(f"   ✗ Error: {error_msg}")
            clients_data.append({
                'client_name': client['name'],
                'property_id': client['property_id'],
                'comparison': {
                    'current': {},
                    'previous': {},
                    'changes': {},
                    'percent_changes': {},
                    'trend': {}
                }
            })

    # Analyze and display results
    print("\n" + "=" * 80)
    print("📈 MONTH-OVER-MONTH COMPARISON REPORT")
    print(f"Current Month: {datetime.now().strftime('%B %Y')}")
    print("=" * 80 + "\n")

    df = GA4Comparator.analyze_all_clients(clients_data)
    print(GA4Comparator.format_comparison_table(df))

    # Show declining clients
    if args.show_declining:
        print("\n" + "=" * 80)
        print("⚠️  CLIENTS WITH DECLINING TRAFFIC")
        print("=" * 80 + "\n")

        declining = GA4Comparator.get_declining_clients(df, threshold=args.threshold)
        if not declining.empty:
            print(GA4Comparator.format_comparison_table(declining))
            print(f"\n⚠️  {len(declining)} client(s) showing traffic decline")
        else:
            print("✓ No clients with declining traffic")

    print("\n")


def query_specific_client(args):
    """Query a specific client by name or property ID"""
    print("\n🔍 Querying specific client...")
    print("=" * 80)

    # Load environment variables
    load_dotenv()

    # Initialize components
    auth = GA4Authenticator()
    client_manager = ClientManager(args.config)
    ga4_client = auth.get_client()
    query_engine = GA4QueryEngine(ga4_client)

    # Find the client
    client = None
    if args.property_id:
        client = client_manager.get_client_by_property_id(args.property_id)
    elif args.client_name:
        client = client_manager.get_client_by_name(args.client_name)

    if not client:
        print(f"✗ Client not found: {args.client_name or args.property_id}")
        print("\nAvailable clients:")
        for c in client_manager.get_all_clients():
            print(f"  - {c['name']} (ID: {c['property_id']})")
        return

    print(f"Found: {client['name']}\n")

    # Get data based on period
    if args.period == 'current':
        print("Fetching current month data...")
        data = query_engine.get_current_month_data(client['property_id'])
        period_label = "Current Month"
    elif args.period == 'previous':
        print("Fetching previous month data...")
        data = query_engine.get_previous_month_data(client['property_id'])
        period_label = "Previous Month"
    elif args.period == 'last30':
        print("Fetching last 30 days data...")
        data = query_engine.get_last_30_days_data(client['property_id'])
        period_label = "Last 30 Days"
    else:  # compare
        print("Fetching current and previous month data...")
        current_data = query_engine.get_current_month_data(client['property_id'])
        previous_data = query_engine.get_previous_month_data(client['property_id'])

        if current_data.get('success') and previous_data.get('success'):
            comparison = GA4Comparator.compare_month_over_month(current_data, previous_data)
            print(GA4Comparator.format_single_client_report(
                client['name'],
                comparison,
                client['property_id']
            ))
        else:
            error_msg = current_data.get('error') or previous_data.get('error')
            print(f"✗ Error: {error_msg}")
        return

    # Display single period data
    if data.get('success'):
        print("\n" + "=" * 80)
        print(f"{period_label.upper()} - {client['name']}")
        print(f"Property ID: {client['property_id']}")
        print("=" * 80 + "\n")

        metrics = data.get('metrics', {})
        metrics_table = []
        for metric, value in metrics.items():
            metrics_table.append({
                'Metric': metric.replace('total', '').replace('screen', '').replace('page', ''),
                'Value': f"{int(value):,}"
            })

        from tabulate import tabulate
        print(tabulate(metrics_table, headers='keys', tablefmt='grid'))
        print("\n")
    else:
        print(f"✗ Error: {data.get('error')}")


def list_clients(args):
    """List all configured clients"""
    load_dotenv()

    client_manager = ClientManager(args.config)
    clients = client_manager.get_all_clients()

    print("\n📋 Configured GA4 Client Accounts")
    print("=" * 80 + "\n")

    for i, client in enumerate(clients, 1):
        print(f"{i}. {client['name']}")
        print(f"   Property ID: {client['property_id']}")
        if client.get('description'):
            print(f"   Description: {client['description']}")
        print()


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='GA4 Client Query Tool - Query multiple client GA4 accounts',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Query all clients with month-over-month comparison
  python main.py all

  # Show only declining clients
  python main.py all --show-declining

  # Query specific client by name
  python main.py query --name "Client A"

  # Query specific client with comparison
  python main.py query --name "Client A" --period compare

  # Query by property ID
  python main.py query --property-id "123456789"

  # List all configured clients
  python main.py list
        """
    )

    parser.add_argument(
        '--config',
        default='config/clients.json',
        help='Path to clients configuration file (default: config/clients.json)'
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # "all" command - query all clients
    all_parser = subparsers.add_parser('all', help='Query all client accounts')
    all_parser.add_argument(
        '--show-declining',
        action='store_true',
        help='Show clients with declining traffic'
    )
    all_parser.add_argument(
        '--threshold',
        type=float,
        default=-5.0,
        help='Decline threshold percentage (default: -5.0)'
    )

    # "query" command - query specific client
    query_parser = subparsers.add_parser('query', help='Query specific client')
    query_parser.add_argument(
        '--name',
        dest='client_name',
        help='Client name (partial match supported)'
    )
    query_parser.add_argument(
        '--property-id',
        help='GA4 property ID'
    )
    query_parser.add_argument(
        '--period',
        choices=['current', 'previous', 'last30', 'compare'],
        default='compare',
        help='Time period to query (default: compare)'
    )

    # "list" command - list all clients
    list_parser = subparsers.add_parser('list', help='List all configured clients')

    args = parser.parse_args()

    # Check if no command provided
    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == 'all':
            query_all_clients(args)
        elif args.command == 'query':
            if not args.client_name and not args.property_id:
                query_parser.error('Either --name or --property-id is required')
            query_specific_client(args)
        elif args.command == 'list':
            list_clients(args)
    except FileNotFoundError as e:
        print(f"\n✗ Error: {e}\n")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
