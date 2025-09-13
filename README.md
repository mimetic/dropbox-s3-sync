# Dropbox to S3 Sync

**Version: 04.18**

A self-contained macOS GUI application that syncs Dropbox files directly to Amazon S3 or Glacier storage using rclone, without downloading files to your local machine first.

## Features

- **Self-contained macOS app** - No external dependencies required
- Direct sync from Dropbox to S3/Glacier without local storage
- Sync entire Dropbox or specific folders
- Support for S3 and Glacier destinations with multiple storage classes
- Dry-run mode for testing sync operations
- Auto-retry on connection errors with configurable settings
- Real-time sync progress and logging
- Save and load sync configurations
- Stop sync functionality

## Requirements

For **using** the app:
- macOS 10.14 or later
- No additional dependencies (everything is bundled!)

For **building** the app from source:
- macOS with Xcode command line tools
- Python 3.8 or later
- rclone installed (`brew install rclone`)

## Quick Start

### Option 1: Build and Install

1. Build the self-contained app:
   ```bash
   ./build.sh
   ```

2. Install to Applications folder:
   ```bash
   ./install.sh
   ```

3. Launch from Applications, Spotlight, or Launchpad

### Option 2: Direct Usage

1. Double-click `Dropbox S3 Sync.app` in Finder
2. Or run: `open "Dropbox S3 Sync.app"`

## First Time Setup

1. **Configure rclone remotes** (one-time setup):
   ```bash
   rclone config
   ```
   - Set up Dropbox remote with OAuth
   - Set up S3 remote with access keys

2. **Use the app**:
   - Configure Dropbox settings
   - Configure S3/Glacier settings
   - Test connections
   - Run sync (try dry-run first)

## App Bundle Structure

The self-contained app includes everything needed:

```
Dropbox S3 Sync.app/
├── Contents/
│   ├── Info.plist                    # App metadata
│   ├── MacOS/
│   │   ├── dropbox-s3-sync           # Main PyInstaller executable
│   │   └── dropbox-s3-sync-wrapper   # Launcher script
│   └── Resources/
│       ├── bin/
│       │   └── rclone                # Bundled rclone binary
│       ├── icon.png                  # App icon
│       └── [Python runtime]          # All dependencies included
```

## Configuration

The application stores configuration in `~/.dropbox-s3-sync/config.json`. You can manually edit this file or use the GUI to configure:

- Dropbox remote settings
- S3 bucket and region
- Storage class options
- Sync options (dry-run, delete destination, etc.)
- Retry settings

## Building from Source

### Build Self-Contained App

```bash
# Build the complete, self-contained macOS app bundle
./build.sh

# This creates an app with:
# - Python interpreter and all dependencies
# - Bundled rclone binary  
# - All application code and resources
# - No external dependencies required
```

### Install to Applications

```bash
# Install the app to /Applications folder
./install.sh

# The installer will:
# - Copy the app to Applications
# - Set proper permissions
# - Verify the installation
# - Optionally launch the app
```

### Verify Installation

```bash
# Verify the app bundle is properly built
./verify-app-bundle.sh
```

## Troubleshooting

### Build Issues

- **PyInstaller not found**: Run `pip3 install pyinstaller`
- **rclone not found**: Install with `brew install rclone`
- **Python version issues**: Ensure Python 3.8+ is installed

### Runtime Issues

- **App won't launch**: Check Console.app for error messages
- **rclone commands fail**: Verify rclone configuration with `rclone config show`
- **Permission errors**: Re-run the installer with `./install.sh`

## Version History

- **04.18**: Self-contained app bundle with PyInstaller, bundled rclone
- **04.17**: Enhanced GUI with stop button and path validation
- Previous versions: Basic functionality and GUI improvements

## License

This project is provided as-is for personal use.
