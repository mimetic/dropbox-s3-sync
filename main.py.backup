#!/usr/bin/env python3
"""
Dropbox to S3 Sync Application
Main entry point for the GUI application that syncs Dropbox to S3/Glacier using rclone.

Version: 01.00
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from gui.main_window import MainWindow
import tkinter as tk


def main():
    """Main entry point for the application."""
    try:
        # Create the main window
        root = tk.Tk()
        app = MainWindow(root)
        
        # Start the GUI event loop
        root.mainloop()
        
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
