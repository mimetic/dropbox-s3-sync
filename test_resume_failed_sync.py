#!/usr/bin/env python3

"""
Test script to verify resume functionality works for failed syncs
Version: 01.00
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config.config_manager import ConfigManager


def test_resume_logic():
    """Test the resume logic for failed syncs."""
    print("Resume Logic Test - Failed Sync")
    print("=" * 40)
    
    config = ConfigManager()
    
    # Check current state
    last_sync = config.get_last_sync_info()
    print(f"Current sync status: {last_sync['status']}")
    print(f"Source: {last_sync['source']}")
    print(f"Destination: {last_sync['destination']}")
    print(f"Timestamp: {last_sync['timestamp']}")
    print(f"Was dry run: {last_sync['dry_run']}")
    print()
    
    # Test the has_interrupted_sync method
    can_resume = config.has_interrupted_sync()
    print(f"Can resume according to has_interrupted_sync(): {can_resume}")
    
    if last_sync['status'] == 'failed':
        print("✅ Status is 'failed' - button should be active")
        if can_resume:
            print("✅ has_interrupted_sync() correctly returns True for failed syncs")
        else:
            print("❌ has_interrupted_sync() incorrectly returns False for failed syncs")
    elif last_sync['status'] == 'in_progress':
        print("✅ Status is 'in_progress' - button should be active")
        if can_resume:
            print("✅ has_interrupted_sync() correctly returns True for interrupted syncs")
        else:
            print("❌ has_interrupted_sync() incorrectly returns False for interrupted syncs")
    elif last_sync['status'] == 'completed':
        print("ℹ️  Status is 'completed' - button should be inactive")
        if not can_resume:
            print("✅ has_interrupted_sync() correctly returns False for completed syncs")
        else:
            print("❌ has_interrupted_sync() incorrectly returns True for completed syncs")
    else:
        print(f"ℹ️  Status is '{last_sync['status']}' - button should be inactive")
        if not can_resume:
            print("✅ has_interrupted_sync() correctly returns False")
        else:
            print("❌ has_interrupted_sync() incorrectly returns True")
    
    print()
    print("Expected behavior:")
    print("• failed or in_progress → Resume button active ✅")
    print("• completed or never_run → Resume button inactive ❌")
    
    return can_resume


if __name__ == "__main__":
    can_resume = test_resume_logic()
    print()
    print("🎯 Result:")
    if can_resume:
        print("✅ Resume button should be ACTIVE - you can retry the failed sync!")
    else:
        print("❌ Resume button should be INACTIVE - no resumable sync found.")
