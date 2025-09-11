# Dropbox S3 Sync macOS App Bundle

## Version 04.17

This is a native macOS application bundle for the Dropbox S3 Sync tool with enhanced retry and resume functionality.

## Features

✅ **Native macOS App**: Double-click to launch from Finder
✅ **Auto-retry on connection drops**: Configurable retry logic
✅ **Resume interrupted syncs**: Continue where you left off
✅ **macOS folder selection**: Native file picker integration
✅ **Smart dependency checking**: Validates Python and rclone
✅ **Error handling**: User-friendly error dialogs

## How to Launch

### Method 1: Finder (Recommended)
1. Open Finder
2. Navigate to your project directory
3. Double-click on `Dropbox S3 Sync.app`

### Method 2: Command Line
```bash
open "Dropbox S3 Sync.app"
```

### Method 3: Direct Execution
```bash
"Dropbox S3 Sync.app/Contents/MacOS/dropbox-s3-sync"
```

## Requirements

- **Python 3**: The app will check and prompt if missing
- **rclone**: Required for syncing operations
- **macOS 10.14+**: Mojave or later

## What the App Does

1. **Dependency Check**: Verifies Python and rclone are installed
2. **Auto-Install**: Attempts to install Python dependencies if needed
3. **Launch GUI**: Starts the full-featured Dropbox S3 Sync interface
4. **Error Handling**: Shows native macOS alerts for any issues

## Troubleshooting

### App Won't Launch
- Check that Python 3 is installed: `python3 --version`
- Check that rclone is installed: `rclone --version`
- Run the verification script: `./verify-app-bundle.sh`

### Permission Issues
```bash
chmod +x "Dropbox S3 Sync.app/Contents/MacOS/dropbox-s3-sync"
```

### Missing Dependencies
```bash
# Install rclone
brew install rclone

# Install Python dependencies
pip3 install -r requirements.txt
```

## App Bundle Structure

```
Dropbox S3 Sync.app/
├── Contents/
│   ├── Info.plist          # App metadata and configuration
│   ├── MacOS/
│   │   └── dropbox-s3-sync  # Launcher script (executable)
│   └── Resources/
│       └── icon.png         # App icon
└── .localized              # macOS localization marker
```

## New in Version 04.17

- 🔄 **Auto-retry functionality**: Handles connection drops gracefully
- ⏸️ **Resume capability**: Continue interrupted syncs
- 🎛️ **Retry configuration**: Customizable max retries and delay
- 🔔 **Better notifications**: Native macOS error dialogs
- 📱 **Enhanced app bundle**: Proper macOS integration

## Support

If you encounter issues:
1. Run the verification script: `./verify-app-bundle.sh`
2. Check the console output for error messages
3. Ensure all dependencies are properly installed

