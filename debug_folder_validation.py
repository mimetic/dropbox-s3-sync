#!/usr/bin/env python3

"""
Debug script to test folder validation issues
Version: 01.00
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.config.config_manager import ConfigManager
from src.sync.rclone_manager import RcloneManager


def debug_folder_validation():
    """Debug the folder validation issue."""
    print("Dropbox Folder Validation Debug")
    print("=" * 40)
    
    config = ConfigManager()
    rclone = RcloneManager(config)
    
    # Test folders
    test_folders = [
        "Book Projects",
        "Sanchez, Alfredo", 
        "Gross Family",
        "NonExistentFolder"
    ]
    
    remote_name = "dropbox"
    
    for folder in test_folders:
        print(f"\n🔍 Testing folder: '{folder}'")
        
        # Test direct rclone command
        import subprocess
        try:
            result = subprocess.run([
                "rclone", "ls", f"{remote_name}:{folder}", "--max-depth", "1"
            ], capture_output=True, text=True, timeout=30)
            
            direct_success = result.returncode == 0
            print(f"  Direct rclone command: {'✅ SUCCESS' if direct_success else '❌ FAILED'}")
            if not direct_success:
                print(f"    Error: {result.stderr}")
            else:
                lines = len([line for line in result.stdout.split('\n') if line.strip()])
                print(f"    Found {lines} items")
                
        except subprocess.TimeoutExpired:
            print("  Direct rclone command: ❌ TIMEOUT")
            direct_success = False
        except Exception as e:
            print(f"  Direct rclone command: ❌ ERROR - {e}")
            direct_success = False
        
        # Test app validation method
        try:
            app_success = rclone.validate_dropbox_folder(remote_name, folder)
            print(f"  App validation method: {'✅ SUCCESS' if app_success else '❌ FAILED'}")
        except Exception as e:
            print(f"  App validation method: ❌ ERROR - {e}")
            app_success = False
        
        # Compare results
        if direct_success != app_success:
            print(f"  ⚠️  MISMATCH! Direct: {direct_success}, App: {app_success}")
        else:
            print(f"  ✅ MATCH - Both methods agree")
    
    print("\n" + "=" * 40)
    print("📋 DIAGNOSIS:")
    
    # Check app validation logic in detail
    print("\n🔧 Checking app validation logic...")
    
    # Test the problematic folder in detail
    folder = "Book Projects"
    print(f"\nDetailed test of '{folder}':")
    
    # Check path cleaning
    cleaned_path = folder.strip().lstrip('/')
    print(f"  Original path: '{folder}'")
    print(f"  Cleaned path: '{cleaned_path}'")
    
    # Test the _run_command method directly
    cmd = ["rclone", "ls", f"{remote_name}:{cleaned_path}", "--max-depth", "1"]
    print(f"  Command: {' '.join(cmd)}")
    
    success, output = rclone._run_command(cmd, timeout=30)
    print(f"  _run_command result: {'✅ SUCCESS' if success else '❌ FAILED'}")
    print(f"  Output length: {len(output)}")
    if output:
        print(f"  First 200 chars: {repr(output[:200])}")


if __name__ == "__main__":
    debug_folder_validation()
