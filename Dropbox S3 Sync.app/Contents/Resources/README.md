# Dropbox to S3 Sync Application

Version: 01.00

A Python GUI application that syncs Dropbox files directly to Amazon S3 or Glacier storage using rclone, without downloading files to your local machine first. Created using Warp AI.

## Features

- Direct sync from Dropbox to S3/Glacier without local storage
- GUI interface for easy configuration
- Support for both S3 and Glacier storage classes
- Dry-run mode for testing sync operations
- Configurable sync options and logging

## Prerequisites

- Python 3.8 or higher
- rclone installed and configured
- Dropbox account with API access
- AWS account with S3/Glacier access

## Installation

1. Clone this repository:
   ```bash
   git clone <repository-url>
   cd dropbox-s3-sync
   ```

2. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install and configure rclone:
   ```bash
   # Install rclone (macOS)
   brew install rclone
   
   # Configure Dropbox remote
   rclone config
   
   # Configure S3 remote
   rclone config
   ```

## Usage

1. Run the application:
   ```bash
   python main.py
   ```

2. Configure your Dropbox and S3/Glacier settings in the GUI

3. Test with dry-run mode first to verify the sync operation

4. Execute the actual sync when ready

## Configuration

The application stores configuration in `~/.dropbox-s3-sync/config.json`. You can manually edit this file or use the GUI to configure:

- Dropbox remote settings
- S3 bucket and region
- Glacier vault settings
- Sync options (dry-run, delete destination, etc.)

## Requirements

See `requirements.txt` for Python dependencies.

## License

MIT License - see LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request
