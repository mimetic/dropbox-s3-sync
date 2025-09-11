"""
Configuration Manager for Dropbox to S3 Sync Application
Handles loading and saving of application settings.

Version: 04.16
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional


class ConfigManager:
    """Manages application configuration settings."""
    
    def __init__(self):
        self.config_dir = Path.home() / ".dropbox-s3-sync"
        self.config_file = self.config_dir / "config.json"
        self._config = {}
        self._load_config()
    
    def _load_config(self):
        """Load configuration from file."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    self._config = json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading config: {e}")
                self._config = self._get_default_config()
        else:
            self._config = self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration settings."""
        return {
            "dropbox": {
                "remote_name": "dropbox",
                "configured": False,
                "sync_entire_drive": True,
                "folder_path": ""
            },
            "s3": {
                "remote_name": "s3",
                "bucket": "",
                "region": "us-east-1",
                "storage_class": "STANDARD",
                "configured": False
            },
            "glacier": {
                "remote_name": "glacier",
                "vault": "",
                "region": "us-east-1",
                "configured": False
            },
            "sync": {
                "dry_run": True,
                "delete_destination": False,
                "log_level": "INFO"
            }
        }
    
    def save_config(self):
        """Save configuration to file."""
        self.config_dir.mkdir(parents=True, exist_ok=True)
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self._config, f, indent=2)
        except IOError as e:
            print(f"Error saving config: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value using dot notation."""
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value
    
    def set(self, key: str, value: Any):
        """Set a configuration value using dot notation."""
        keys = key.split('.')
        config = self._config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value
    
    def get_all(self) -> Dict[str, Any]:
        """Get all configuration settings."""
        return self._config.copy()
