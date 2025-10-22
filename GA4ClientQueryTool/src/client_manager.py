"""
Client account manager for handling multiple GA4 properties
"""
import json
import os
from typing import List, Dict, Optional


class ClientManager:
    """Manages multiple client GA4 properties"""

    def __init__(self, config_path='config/clients.json'):
        """
        Initialize client manager

        Args:
            config_path: Path to clients configuration JSON file
        """
        self.config_path = config_path
        self.clients = []
        self.load_clients()

    def load_clients(self):
        """Load client configurations from JSON file"""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(
                f"Client configuration not found at: {self.config_path}. "
                "Please create this file based on config/clients.json.example"
            )

        with open(self.config_path, 'r') as f:
            data = json.load(f)
            self.clients = data.get('clients', [])

        if not self.clients:
            raise ValueError("No clients found in configuration file")

    def get_all_clients(self) -> List[Dict]:
        """
        Get all client configurations

        Returns:
            List of client dictionaries
        """
        return self.clients

    def get_client_by_name(self, name: str) -> Optional[Dict]:
        """
        Get specific client by name

        Args:
            name: Client name (case-insensitive, partial match)

        Returns:
            Client dictionary or None if not found
        """
        name_lower = name.lower()
        for client in self.clients:
            if name_lower in client['name'].lower():
                return client
        return None

    def get_client_by_property_id(self, property_id: str) -> Optional[Dict]:
        """
        Get specific client by property ID

        Args:
            property_id: GA4 property ID

        Returns:
            Client dictionary or None if not found
        """
        for client in self.clients:
            if client['property_id'] == property_id:
                return client
        return None

    def add_client(self, name: str, property_id: str, description: str = ""):
        """
        Add a new client to configuration

        Args:
            name: Client name
            property_id: GA4 property ID
            description: Optional description
        """
        new_client = {
            "name": name,
            "property_id": property_id,
            "description": description
        }
        self.clients.append(new_client)
        self.save_clients()

    def save_clients(self):
        """Save client configurations to JSON file"""
        with open(self.config_path, 'w') as f:
            json.dump({"clients": self.clients}, f, indent=2)
