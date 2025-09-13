"""
Rclone Manager for Dropbox to S3 Sync Application
Handles all rclone command execution and process management.

Version: 04.16
"""

import subprocess
import shlex
import logging
from typing import Callable, Optional, List
from pathlib import Path

from config.config_manager import ConfigManager


class RcloneManager:
    """Manages rclone operations for syncing Dropbox to S3/Glacier."""
    
    def __init__(self, config: ConfigManager):
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        
    def _run_command(self, cmd: List[str], callback: Optional[Callable[[str], None]] = None) -> tuple[bool, str]:
        """Execute an rclone command and return success status and output."""
        try:
            # Log the command being executed
            cmd_str = ' '.join(shlex.quote(arg) for arg in cmd)
            if callback:
                callback(f"Executing: {cmd_str}")
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            output_lines = []
            
            # Read output line by line in real time
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    line = output.strip()
                    output_lines.append(line)
                    if callback:
                        callback(line)
            
            # Wait for process to complete
            return_code = process.poll()
            full_output = '\n'.join(output_lines)
            
            success = return_code == 0
            
            if not success and callback:
                callback(f"Command failed with return code: {return_code}")
                
            return success, full_output
            
        except FileNotFoundError:
            error_msg = "rclone not found. Please install rclone and ensure it's in your PATH."
            if callback:
                callback(error_msg)
            return False, error_msg
            
        except Exception as e:
            error_msg = f"Error executing rclone command: {str(e)}"
            if callback:
                callback(error_msg)
            return False, error_msg
    
    def test_dropbox_connection(self, remote_name: str) -> bool:
        """Test connection to Dropbox remote."""
        cmd = ["rclone", "ls", f"{remote_name}:", "--max-depth", "1"]
        success, output = self._run_command(cmd)
        return success
    
    def test_s3_connection(self, remote_name: str, bucket: str) -> bool:
        """Test connection to S3 remote."""
        if not bucket:
            return False
            
        cmd = ["rclone", "ls", f"{remote_name}:{bucket}", "--max-depth", "1"]
        success, output = self._run_command(cmd)
        return success
    
    def sync(self, source: str, destination: str, dry_run: bool = True, 
             delete: bool = False, callback: Optional[Callable[[str], None]] = None) -> bool:
        """
        Sync files from source to destination using rclone.
        
        Args:
            source: Source path (e.g., "dropbox:" or "dropbox:folder/path")
            destination: Destination path (e.g., "s3:bucket-name")
            dry_run: If True, only show what would be done
            delete: If True, delete files in destination not in source
            callback: Function to call with output messages
        """
        if callback:
            callback(f"Source: {source}")
            callback(f"Destination: {destination}")
        
        cmd = ["rclone", "sync", source, destination]
        
        # Add dry run flag
        if dry_run:
            cmd.append("--dry-run")
        
        # Add delete flag
        if delete:
            cmd.append("--delete-during")
        
        # Add verbose output for better user feedback
        cmd.extend(["--verbose", "--progress"])
        
        # Add stats to show transfer progress
        cmd.extend(["--stats", "10s"])
        
        # Add storage class if it's S3
        storage_class = self.config.get("s3.storage_class", "STANDARD")
        if "s3:" in destination and storage_class != "STANDARD":
            cmd.extend(["--s3-storage-class", storage_class])
        
        if callback:
            if dry_run:
                callback("Starting dry run (no files will be transferred)")
            else:
                callback("Starting actual file transfer")
                
        success, output = self._run_command(cmd, callback)
        
        if success and callback:
            if dry_run:
                callback("Dry run completed successfully")
            else:
                callback("File sync completed successfully")
                
        # Store sync information in config for resume capability
        if not dry_run:
            self.config.set("last_sync.source", source)
            self.config.set("last_sync.destination", destination)
            self.config.set("last_sync.timestamp", 
                           __import__('datetime').datetime.now().isoformat())
            self.config.set("last_sync.status", "success" if success else "failed")
            self.config.set("last_sync.dry_run", dry_run)
            self.config.save_config()
                
        return success
        if not dry_run:
            self.config.set("last_sync.source", source)
            self.config.set("last_sync.destination", destination)
            self.config.set("last_sync.timestamp", 
                           __import__('datetime').datetime.now().isoformat())
            self.config.set("last_sync.status", "success" if success else "failed")
            self.config.set("last_sync.dry_run", dry_run)
            self.config.save_config()
                
        return success
    
    def list_remotes(self) -> List[str]:
        """List all configured rclone remotes."""
        cmd = ["rclone", "listremotes"]
        success, output = self._run_command(cmd)
        
        if success:
            # Remove the ':' suffix from each remote name
            remotes = [line.rstrip(':') for line in output.split('\n') if line.strip()]
            return remotes
        
        return []
    
    def get_remote_info(self, remote_name: str) -> dict:
        """Get information about a specific remote."""
        cmd = ["rclone", "config", "show", remote_name]
        success, output = self._run_command(cmd)
        
        if success:
            # Parse the config output (basic parsing)
            info = {}
            for line in output.split('\n'):
                if '=' in line:
                    key, value = line.split('=', 1)
                    info[key.strip()] = value.strip()
            return info
        
        return {}
    
    def check_quota(self, remote_name: str) -> Optional[dict]:
        """Check quota/usage information for a remote."""
        cmd = ["rclone", "about", f"{remote_name}:"]
        success, output = self._run_command(cmd)
        
        if success:
            # Parse quota information
            quota_info = {}
            for line in output.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    quota_info[key.strip()] = value.strip()
            return quota_info
        
        return None
    
    def estimate_transfer_size(self, source: str, destination: str) -> Optional[str]:
        """Estimate the size of files to be transferred."""
        cmd = ["rclone", "size", source]
        success, output = self._run_command(cmd)
        
        if success:
            # Extract size information from output
            for line in output.split('\n'):
                if 'Total objects:' in line or 'Total size:' in line:
                    return line
                    
        return None
    
    def validate_folder_path(self, remote_name: str, folder_path: str) -> bool:
        """Validate that a folder path exists in the Dropbox remote."""
        if not folder_path:
            return True  # Empty path means root, which should always exist
        
        # Normalize the folder path
        folder_path = folder_path.strip('/').replace('\\', '/')
        full_path = f"{remote_name}:{folder_path}"
        
        cmd = ["rclone", "lsd", full_path, "--max-depth", "1"]
        success, output = self._run_command(cmd)
        return success
