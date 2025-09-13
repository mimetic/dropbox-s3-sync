"""
Rclone Manager for Dropbox to S3 Sync Application
Handles all rclone command execution and process management with connection monitoring and retry logic.

Version: 04.20 - Smart log filtering for existing files
"""

import subprocess
import shlex
import logging
import time
import signal
import threading
from typing import Callable, Optional, List
from pathlib import Path

from config.config_manager import ConfigManager


class RcloneManager:
    """Manages rclone operations for syncing Dropbox to S3/Glacier with automatic retry capabilities."""
    
    def __init__(self, config: ConfigManager):
        self.config = config
        self.logger = logging.getLogger(__name__)
        self.current_process = None
        self.sync_interrupted = False
        self.retry_timer = None
        
        # Set up logging
        logging.basicConfig(level=logging.INFO)
        
    def _run_command(self, cmd: List[str], callback: Optional[Callable[[str], None]] = None) -> tuple[bool, str]:
        """Execute an rclone command and return success status and output."""
        try:
            # Log the command being executed
            cmd_str = ' '.join(shlex.quote(arg) for arg in cmd)
            if callback:
                callback(f"Executing: {cmd_str}")
            
            self.current_process = subprocess.Popen(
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
                output = self.current_process.stdout.readline()
                if output == '' and self.current_process.poll() is not None:
                    break
                if output:
                    line = output.strip()
                    output_lines.append(line)
                    if callback:
                        callback(line)
                    
                    # Check for connection errors
                    if self._is_connection_error(line) and callback:
                        callback("⚠️ Connection issue detected")
            
            # Wait for process to complete
            return_code = self.current_process.poll()
            full_output = '\n'.join(output_lines)
            
            success = return_code == 0
            
            if not success and callback:
                callback(f"Command failed with return code: {return_code}")
                # Check if it's a network-related failure
                if self._is_network_failure(full_output):
                    callback("🔌 Network-related failure detected")
                
            self.current_process = None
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
    
    def _is_connection_error(self, line: str) -> bool:
        """Check if a line indicates a connection error."""
        connection_errors = [
            'connection reset',
            'timeout',
            'network unreachable',
            'connection refused',
            'temporary failure',
            'i/o timeout',
            'context deadline exceeded',
            'connection lost',
            'dial tcp'
        ]
        return any(error.lower() in line.lower() for error in connection_errors)
    
    def _is_network_failure(self, output: str) -> bool:
        """Check if the output indicates a network failure."""
        network_failures = [
            'network error',
            'connection failed',
            'dns lookup failed',
            'ssl error',
            'certificate error',
            'too many requests',
            'rate limit'
        ]
        return any(failure.lower() in output.lower() for failure in network_failures)
    
    def _should_show_log_line(self, line: str, files_transferred: int) -> bool:
        """Determine if a log line should be shown based on transfer activity."""
        line_lower = line.lower()
        
        # Always show important messages
        important_patterns = [
            'error', 'failed', 'warning', 'retry', 'connection',
            'starting', 'completed', 'interrupted', 'executing',
            'source:', 'destination:', 'safe mode', 'sync mode'
        ]
        
        if any(pattern in line_lower for pattern in important_patterns):
            return True
            
        # If no files are being transferred, suppress verbose stats
        if files_transferred == 0:
            stats_patterns = [
                'transferred:', 'checks:', 'elapsed time:',
                'transferring:', 'checking:', 'errors:', 'checks:',
                '* /', '✓ /'
            ]
            
            # Don't show stats if no transfers are happening
            if any(pattern in line_lower for pattern in stats_patterns):
                return False
                
        return True
    
    def _run_sync_command(self, cmd: List[str], callback: Optional[Callable[[str], None]] = None) -> tuple[bool, str]:
        """Execute a sync command with smart log filtering for existing files."""
        try:
            # Log the command being executed
            cmd_str = ' '.join(shlex.quote(arg) for arg in cmd)
            if callback:
                callback(f"Executing: {cmd_str}")
            
            self.current_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            output_lines = []
            files_transferred = 0
            in_final_stats = False
            
            # Read output line by line in real time
            while True:
                output = self.current_process.stdout.readline()
                if output == '' and self.current_process.poll() is not None:
                    break
                if output:
                    line = output.strip()
                    output_lines.append(line)
                    
                    # Track transfers
                    if 'transferred:' in line.lower():
                        # Extract number of files transferred
                        try:
                            parts = line.split()
                            for i, part in enumerate(parts):
                                if 'transferred:' in part.lower():
                                    if i + 1 < len(parts):
                                        files_transferred = int(parts[i + 1])
                                    break
                        except (ValueError, IndexError):
                            pass
                    
                    # Show summary message for no-transfer scenarios
                    if files_transferred == 0 and 'transferred:' in line.lower():
                        if callback:
                            callback("📁 All files already exist at destination - no transfer needed")
                        continue
                        
                    # Filter output based on transfer activity
                    if callback and self._should_show_log_line(line, files_transferred):
                        callback(line)
                    
                    # Check for connection errors
                    if self._is_connection_error(line) and callback:
                        callback("⚠️ Connection issue detected")
            
            # Wait for process to complete
            return_code = self.current_process.poll()
            full_output = '\n'.join(output_lines)
            
            success = return_code == 0
            
            if not success and callback:
                callback(f"Command failed with return code: {return_code}")
                # Check if it's a network-related failure
                if self._is_network_failure(full_output):
                    callback("🔌 Network-related failure detected")
                
            self.current_process = None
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
    
    def interrupt_sync(self):
        """Interrupt the current sync operation."""
        self.sync_interrupted = True
        if self.current_process:
            try:
                self.current_process.terminate()
                # Wait a bit for graceful termination
                time.sleep(2)
                if self.current_process.poll() is None:
                    self.current_process.kill()
            except Exception as e:
                self.logger.error(f"Error interrupting sync: {e}")
    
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
    
    def sync_with_retry(self, source: str, destination: str, dry_run: bool = True, 
                       delete: bool = False, callback: Optional[Callable[[str], None]] = None) -> bool:
        """
        Sync with automatic retry on connection failures.
        """
        max_retries = self.config.get("sync.max_retries", 3)
        retry_delay = self.config.get("sync.retry_delay", 30)
        auto_retry = self.config.get("sync.auto_retry", True)
        
        # Mark sync as starting
        self.config.mark_sync_interrupted(source, destination, 0)
        
        retry_count = 0
        
        while retry_count <= max_retries:
            if callback:
                if retry_count > 0:
                    callback(f"🔄 Retry attempt {retry_count}/{max_retries}")
                
            success = self.sync(source, destination, dry_run, delete, callback)
            
            if success or not auto_retry:
                self.config.mark_sync_completed(success)
                return success
            
            # Failed - check if we should retry
            retry_count += 1
            if retry_count <= max_retries:
                self.config.increment_retry_count()
                
                if callback:
                    callback(f"⏳ Waiting {retry_delay} seconds before retry...")
                
                # Wait before retry (interruptible)
                for i in range(retry_delay):
                    if self.sync_interrupted:
                        if callback:
                            callback("🛑 Sync interrupted by user")
                        return False
                    time.sleep(1)
            else:
                if callback:
                    callback(f"❌ Max retries ({max_retries}) exceeded")
                self.config.mark_sync_completed(False)
                return False
        
        return False
    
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
        self.sync_interrupted = False
        
        if callback:
            callback(f"📁 Source: {source}")
            callback(f"🎯 Destination: {destination}")
        
        # CRITICAL SAFETY: Use 'copy' by default (safe), only use 'sync' (deletes files) when explicitly requested
        if delete:
            cmd = ["rclone", "sync", source, destination]
            if callback:
                callback("⚠️ WARNING: Using SYNC mode - files in destination not in source will be DELETED!")
        else:
            cmd = ["rclone", "copy", source, destination]
            if callback:
                callback("🛡️ SAFE MODE: Using COPY mode - destination files will be preserved")
        
        # Add dry run flag
        if dry_run:
            cmd.append("--dry-run")
        
        # Add verbose output for better user feedback
        cmd.extend(["--verbose", "--progress"])
        
        # Add stats to show transfer progress
        cmd.extend(["--stats", "10s"])
        
        # Add retry flags for better reliability
        cmd.extend(["--retries", "3", "--low-level-retries", "10"])
        
        # Add storage class if it's S3
        storage_class = self.config.get("s3.storage_class", "STANDARD")
        if "s3:" in destination and storage_class != "STANDARD":
            cmd.extend(["--s3-storage-class", storage_class])
        
        if callback:
            if dry_run:
                callback("🧪 Starting dry run (no files will be transferred)")
            else:
                callback("🚀 Starting actual file transfer")
                
        success, output = self._run_sync_command(cmd, callback)
        
        if success and callback:
            if dry_run:
                callback("✅ Dry run completed successfully")
            else:
                callback("✅ File sync completed successfully")
        elif not success and callback:
            if self.sync_interrupted:
                callback("⏹️ Sync was interrupted")
            else:
                callback("❌ Sync failed")
                
        return success
    
    def resume_sync(self, callback: Optional[Callable[[str], None]] = None) -> bool:
        """Resume an interrupted sync operation."""
        resumable_sync = self.config.get_resumable_sync()
        if not resumable_sync:
            if callback:
                callback("No resumable sync found")
            return False
        
        source = resumable_sync.get("source")
        destination = resumable_sync.get("destination")
        dry_run = resumable_sync.get("dry_run", False)
        retry_count = resumable_sync.get("retry_count", 0)
        
        if callback:
            callback(f"🔄 Resuming sync from {source} to {destination}")
            callback(f"Previous retry count: {retry_count}")
        
        # Use sync_with_retry to continue with retry logic
        return self.sync_with_retry(source, destination, dry_run, callback=callback)
    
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
