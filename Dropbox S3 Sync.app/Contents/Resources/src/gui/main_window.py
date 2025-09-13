"""
Main Window for Dropbox to S3 Sync Application
Provides the primary GUI interface for configuring and running sync operations.

Version: 04.19 - Stop Button + Path Fix
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import threading
from typing import Optional
import os
from pathlib import Path

from config.config_manager import ConfigManager
from sync.rclone_manager import RcloneManager


class MainWindow:
    """Main application window with sync configuration and controls."""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.config = ConfigManager()
        self.rclone = RcloneManager(self.config)
        
        self.setup_window()
        self.create_widgets()
        self.load_config_values()
        
    def setup_window(self):
        """Configure the main window properties."""
        self.root.title("Dropbox to S3 Sync - Version 04.19")
        self.root.geometry("800x700")
        self.root.resizable(True, True)
        
        # Configure grid weights for resizing
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
    def create_widgets(self):
        """Create and arrange all GUI widgets."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.grid_rowconfigure(4, weight=1)  # Log area expands
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Dropbox configuration section
        self.create_dropbox_section(main_frame, 0)
        
        # S3/Glacier configuration section
        self.create_s3_section(main_frame, 1)
        
        # Sync options section
        self.create_sync_options(main_frame, 2)
        
        # Control buttons
        self.create_control_buttons(main_frame, 3)
        
        # Log/output area
        self.create_log_area(main_frame, 4)
        
    def create_dropbox_section(self, parent, row):
        """Create Dropbox configuration section."""
        frame = ttk.LabelFrame(parent, text="Dropbox Configuration", padding="10")
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        frame.grid_columnconfigure(1, weight=1)
        
        ttk.Label(frame, text="Remote Name:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.dropbox_remote_var = tk.StringVar(value="dropbox")
        ttk.Entry(frame, textvariable=self.dropbox_remote_var).grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        ttk.Button(frame, text="Test Dropbox Connection", 
                  command=self.test_dropbox_connection).grid(row=0, column=2, padx=(10, 0))
        
        # Sync scope options
        ttk.Label(frame, text="Sync Scope:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.sync_entire_var = tk.BooleanVar(value=True)
        scope_frame = ttk.Frame(frame)
        scope_frame.grid(row=1, column=1, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        ttk.Radiobutton(scope_frame, text="Entire Dropbox", variable=self.sync_entire_var, value=True,
                        command=self.on_scope_change).pack(side=tk.LEFT)
        ttk.Radiobutton(scope_frame, text="Specific Folder", variable=self.sync_entire_var, value=False,
                        command=self.on_scope_change).pack(side=tk.LEFT, padx=(20, 0))
        
        # Folder selection (Dropbox-relative path)
        self.folder_path_var = tk.StringVar()
        ttk.Label(frame, text="Folder Path:").grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=(5, 0))
        self.folder_entry = ttk.Entry(frame, textvariable=self.folder_path_var)
        self.folder_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=(5, 0))
        ttk.Button(frame, text="Browse...", command=self.browse_dropbox_folder).grid(row=2, column=2, padx=(10, 0), pady=(5, 0))
        
    def create_s3_section(self, parent, row):
        """Create S3/Glacier configuration section."""
        frame = ttk.LabelFrame(parent, text="S3/Glacier Configuration", padding="10")
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        frame.grid_columnconfigure(1, weight=1)
        
        # Destination type selection
        ttk.Label(frame, text="Destination:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.dest_type_var = tk.StringVar(value="s3")
        dest_frame = ttk.Frame(frame)
        dest_frame.grid(row=0, column=1, sticky=(tk.W, tk.E))
        ttk.Radiobutton(dest_frame, text="S3", variable=self.dest_type_var, 
                       value="s3", command=self.on_dest_type_change).pack(side=tk.LEFT)
        ttk.Radiobutton(dest_frame, text="Glacier", variable=self.dest_type_var, 
                       value="glacier", command=self.on_dest_type_change).pack(side=tk.LEFT, padx=(20, 0))
        
        # S3 specific fields
        self.s3_frame = ttk.Frame(frame)
        self.s3_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        self.s3_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Label(self.s3_frame, text="S3 Remote:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        self.s3_remote_var = tk.StringVar(value="s3")
        ttk.Entry(self.s3_frame, textvariable=self.s3_remote_var).grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        ttk.Label(self.s3_frame, text="Bucket:").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(5, 0))
        self.s3_bucket_var = tk.StringVar()
        ttk.Entry(self.s3_frame, textvariable=self.s3_bucket_var).grid(row=1, column=1, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Label(self.s3_frame, text="Storage Class:").grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=(5, 0))
        self.storage_class_var = tk.StringVar(value="STANDARD")
        storage_combo = ttk.Combobox(self.s3_frame, textvariable=self.storage_class_var, 
                                    values=["STANDARD", "STANDARD_IA", "GLACIER", "DEEP_ARCHIVE"])
        storage_combo.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=(5, 0))
        
        ttk.Button(self.s3_frame, text="Test S3 Connection", 
                  command=self.test_s3_connection).grid(row=0, column=2, rowspan=3, padx=(10, 0))
        
    def create_sync_options(self, parent, row):
        """Create sync options section."""
        frame = ttk.LabelFrame(parent, text="Sync Options", padding="10")
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        options_frame = ttk.Frame(frame)
        options_frame.pack(fill=tk.X)
        
        self.dry_run_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Dry Run (test mode)", 
                       variable=self.dry_run_var).pack(side=tk.LEFT)
        
        self.delete_dest_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="Delete files not in source", 
                       variable=self.delete_dest_var).pack(side=tk.LEFT, padx=(20, 0))
        
        # Retry options
        retry_frame = ttk.Frame(frame)
        retry_frame.pack(fill=tk.X, pady=(8, 0))
        self.auto_retry_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(retry_frame, text="Auto-retry on connection errors", 
                        variable=self.auto_retry_var).pack(side=tk.LEFT)
        ttk.Label(retry_frame, text="Max retries:").pack(side=tk.LEFT, padx=(20, 5))
        self.max_retries_var = tk.IntVar(value=3)
        ttk.Spinbox(retry_frame, from_=0, to=20, textvariable=self.max_retries_var, width=5).pack(side=tk.LEFT)
        ttk.Label(retry_frame, text="Retry delay (s):").pack(side=tk.LEFT, padx=(20, 5))
        self.retry_delay_var = tk.IntVar(value=30)
        ttk.Spinbox(retry_frame, from_=1, to=600, textvariable=self.retry_delay_var, width=6).pack(side=tk.LEFT)
        
    def create_control_buttons(self, parent, row):
        """Create control buttons section."""
        frame = ttk.Frame(parent)
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.sync_button = ttk.Button(frame, text="Start Sync", command=self.start_sync)
        self.sync_button.pack(side=tk.LEFT)
        
        self.stop_button = ttk.Button(frame, text="Stop Sync", command=self.stop_sync, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=(5, 0))
        
        ttk.Button(frame, text="Save Configuration", 
                  command=self.save_configuration).pack(side=tk.LEFT, padx=(10, 0))
        
        ttk.Button(frame, text="Load Configuration", 
                  command=self.load_configuration).pack(side=tk.LEFT, padx=(10, 0))
        
        ttk.Button(frame, text="Resume Last Sync", 
                  command=self.resume_last_sync).pack(side=tk.LEFT, padx=(10, 0))
        
    def create_log_area(self, parent, row):
        """Create log/output area."""
        frame = ttk.LabelFrame(parent, text="Output Log", padding="5")
        frame.grid(row=row, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 0))
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(frame, height=15, state=tk.DISABLED)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
    def on_dest_type_change(self):
        """Handle destination type change."""
        if self.dest_type_var.get() == "s3":
            self.s3_frame.grid()
        else:
            self.s3_frame.grid_remove()
            
    def on_scope_change(self):
        """Enable/disable folder controls based on scope selection."""
        is_entire = self.sync_entire_var.get()
        state = tk.DISABLED if is_entire else tk.NORMAL
        self.folder_entry.config(state=state)
        
    def browse_dropbox_folder(self):
        """Open macOS folder selection dialog within the local Dropbox folder.
        This uses the local Finder file list rather than calling Dropbox APIs.
        """
        # Try common Dropbox locations
        possible_paths = [
            os.path.expanduser("~/Dropbox"),
            os.path.expanduser("~/Library/CloudStorage/Dropbox"),
        ]
        base_path = None
        for p in possible_paths:
            if os.path.isdir(p):
                # Resolve symlinks to get the real path
                real_path = os.path.realpath(p)
                base_path = real_path
                self.log_message(f"📁 Found Dropbox at: {p} (real path: {real_path})")
                break
        
        if not base_path:
            messagebox.showwarning("Dropbox Not Found", 
                                 "Could not find local Dropbox folder. Please ensure Dropbox is installed and synced.")
            return
        
        initial_dir = base_path
        selected_dir = filedialog.askdirectory(initialdir=initial_dir, title="Select Dropbox Folder")
        if selected_dir:
            # Resolve the selected directory to its real path too
            selected_real = os.path.realpath(selected_dir)
            self.log_message(f"📂 Selected: {selected_dir}")
            self.log_message(f"📂 Selected (real): {selected_real}")
            
            # Convert absolute path to Dropbox-relative using real paths
            if selected_real.startswith(base_path):
                rel = os.path.relpath(selected_real, base_path)
                # Normalize to use forward slashes as rclone expects
                folder_path = rel.replace(os.sep, "/")
                # Handle case where user selects Dropbox root
                if folder_path == ".":
                    folder_path = ""
                self.log_message(f"✅ Relative path: '{folder_path}'")
                self.folder_path_var.set(folder_path)
            else:
                messagebox.showerror("Invalid Selection", 
                                   f"Please select a folder within your Dropbox directory:\n{base_path}\n\nYou selected: {selected_real}")
                self.log_message(f"❌ Selected folder is not within Dropbox base: {base_path}")
                self.log_message(f"❌ Selected real path: {selected_real}")
            
    def test_dropbox_connection(self):
        """Test Dropbox connection."""
        self.log_message("Testing Dropbox connection...")
        # Implementation will be in rclone_manager
        success = self.rclone.test_dropbox_connection(self.dropbox_remote_var.get())
        if success:
            self.log_message("✓ Dropbox connection successful")
            messagebox.showinfo("Success", "Dropbox connection successful!")
        else:
            self.log_message("✗ Dropbox connection failed")
            messagebox.showerror("Error", "Dropbox connection failed. Check your rclone configuration.")
            
    def test_s3_connection(self):
        """Test S3 connection."""
        self.log_message("Testing S3 connection...")
        success = self.rclone.test_s3_connection(self.s3_remote_var.get(), self.s3_bucket_var.get())
        if success:
            self.log_message("✓ S3 connection successful")
            messagebox.showinfo("Success", "S3 connection successful!")
        else:
            self.log_message("✗ S3 connection failed")
            messagebox.showerror("Error", "S3 connection failed. Check your rclone configuration.")
            
    def start_sync(self):
        """Start the sync operation in a separate thread."""
        if not self.validate_config():
            return
            
        self.sync_button.config(state=tk.DISABLED, text="Syncing...")
        self.stop_button.config(state=tk.NORMAL)
        self.log_message("Starting sync operation...")
        
        # Run sync in separate thread to prevent GUI freezing
        sync_thread = threading.Thread(target=self.run_sync)
        sync_thread.daemon = True
        sync_thread.start()
        
    def run_sync(self):
        """Execute the sync operation."""
        try:
            # Build source path based on scope
            remote_name = self.dropbox_remote_var.get().strip()
            source = f"{remote_name}:"
            folder_for_dest = ""
            
            if not self.sync_entire_var.get():
                fp = self.folder_path_var.get().strip()
                if fp:
                    # Ensure no leading/trailing slashes issues
                    fp = fp.lstrip('/').rstrip('/')
                    # Validate that this is a relative path, not absolute
                    if os.path.isabs(fp):
                        self.log_message(f"❌ ERROR: Folder path appears to be absolute: {fp}")
                        self.log_message("⚠️ Please use the Browse button to select a Dropbox folder")
                        return
                    # Keep the original folder path for use in the destination
                    folder_for_dest = fp
                    # Create source path for rclone
                    source = f"{source}{fp}"
                    self.log_message(f"📁 Syncing specific folder: {fp}")
            else:
                self.log_message("🌍 Syncing entire Dropbox")
            
            self.log_message(f"🚀 Final source path: {source}")
            
            # Build destination path - preserve folder structure when syncing specific folder
            base_dest = f"{self.s3_remote_var.get()}:{self.s3_bucket_var.get()}"
            if folder_for_dest:
                # Get the folder name from the full path
                folder_name = folder_for_dest.split('/')[-1]
                dest = f"{base_dest}/{folder_name}"
                self.log_message(f"🎯 Preserving folder structure: {folder_name} will be created on S3")
            else:
                dest = base_dest
            
            self.log_message(f"📋 Final destination path: {dest}")
            
            # Persist retry settings to config
            self.config.set("sync.auto_retry", self.auto_retry_var.get())
            self.config.set("sync.max_retries", int(self.max_retries_var.get()))
            self.config.set("sync.retry_delay", int(self.retry_delay_var.get()))
            self.config.save_config()
            
            # Use retry-aware sync
            success = self.rclone.sync_with_retry(
                source=source,
                destination=dest,
                dry_run=self.dry_run_var.get(),
                delete=self.delete_dest_var.get(),
                callback=self.log_message
            )
            
            if success:
                self.root.after(0, lambda: self.log_message("✓ Sync completed successfully"))
                self.root.after(0, lambda: messagebox.showinfo("Success", "Sync completed successfully!"))
            else:
                self.root.after(0, lambda: self.log_message("✗ Sync failed"))
                self.root.after(0, lambda: messagebox.showerror("Error", "Sync operation failed."))
                
        finally:
            self.root.after(0, lambda: self.sync_button.config(state=tk.NORMAL, text="Start Sync"))
            self.root.after(0, lambda: self.stop_button.config(state=tk.DISABLED))
            
    def validate_config(self):
        """Validate current configuration."""
        if not self.dropbox_remote_var.get().strip():
            messagebox.showerror("Error", "Dropbox remote name is required")
            return False
            
        if not self.s3_remote_var.get().strip():
            messagebox.showerror("Error", "S3 remote name is required")
            return False
            
        if not self.s3_bucket_var.get().strip():
            messagebox.showerror("Error", "S3 bucket name is required")
            return False
            
        return True
        
    def save_configuration(self):
        """Save current configuration to file."""
        self.config.set("dropbox.remote_name", self.dropbox_remote_var.get())
        self.config.set("dropbox.sync_entire_drive", self.sync_entire_var.get())
        self.config.set("dropbox.folder_path", self.folder_path_var.get())
        self.config.set("s3.remote_name", self.s3_remote_var.get())
        self.config.set("s3.bucket", self.s3_bucket_var.get())
        self.config.set("s3.storage_class", self.storage_class_var.get())
        self.config.set("sync.dry_run", self.dry_run_var.get())
        self.config.set("sync.delete_destination", self.delete_dest_var.get())
        
        self.config.save_config()
        self.log_message("Configuration saved")
        messagebox.showinfo("Success", "Configuration saved successfully!")
        
    def load_configuration(self):
        """Load configuration from file."""
        self.load_config_values()
        self.log_message("Configuration loaded")
        messagebox.showinfo("Success", "Configuration loaded successfully!")
        
    def resume_last_sync(self):
        """Resume the last interrupted sync."""
        def do_resume():
            success = self.rclone.resume_sync(callback=self.log_message)
            if success:
                self.root.after(0, lambda: self.log_message("✓ Resume completed successfully"))
                self.root.after(0, lambda: messagebox.showinfo("Success", "Resume completed successfully!"))
            else:
                self.root.after(0, lambda: self.log_message("✗ Resume failed"))
                self.root.after(0, lambda: messagebox.showerror("Error", "Resume failed."))
        
        t = threading.Thread(target=do_resume)
        t.daemon = True
        t.start()
        
    def stop_sync(self):
        """Stop the current sync operation."""
        self.log_message("🛑 Stopping sync operation...")
        self.rclone.interrupt_sync()
        self.stop_button.config(state=tk.DISABLED)
        self.sync_button.config(state=tk.NORMAL, text="Start Sync")
        
    def load_config_values(self):
        """Load configuration values into GUI elements."""
        self.dropbox_remote_var.set(self.config.get("dropbox.remote_name", "dropbox"))
        self.sync_entire_var.set(self.config.get("dropbox.sync_entire_drive", True))
        self.folder_path_var.set(self.config.get("dropbox.folder_path", ""))
        self.s3_remote_var.set(self.config.get("s3.remote_name", "s3"))
        self.s3_bucket_var.set(self.config.get("s3.bucket", ""))
        self.storage_class_var.set(self.config.get("s3.storage_class", "STANDARD"))
        self.dry_run_var.set(self.config.get("sync.dry_run", True))
        self.delete_dest_var.set(self.config.get("sync.delete_destination", False))
        
        # Load retry settings
        self.auto_retry_var.set(self.config.get("sync.auto_retry", True))
        self.max_retries_var.set(self.config.get("sync.max_retries", 3))
        self.retry_delay_var.set(self.config.get("sync.retry_delay", 30))
        
        # Ensure UI reflects scope
        self.on_scope_change()
        
        # Notify if there's an interrupted sync
        if self.config.has_interrupted_sync():
            last = self.config.get("last_sync", {})
            src = last.get("source", "")
            dst = last.get("destination", "")
            self.log_message(f"↻ Interrupted sync detected: {src} -> {dst}. Use 'Resume Last Sync' to continue.")
        
    def log_message(self, message: str):
        """Add a message to the log area."""
        def update_log():
            self.log_text.config(state=tk.NORMAL)
            self.log_text.insert(tk.END, f"{message}\n")
            self.log_text.see(tk.END)
            self.log_text.config(state=tk.DISABLED)
            
        # Ensure GUI updates happen on main thread
        if threading.current_thread() == threading.main_thread():
            update_log()
        else:
            self.root.after(0, update_log)
