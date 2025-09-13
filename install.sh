#!/bin/bash

# Dropbox S3 Sync Installation Script
# Version: 04.18
# Installs the self-contained app to the Applications folder

set -e

APP_NAME="Dropbox S3 Sync"
VERSION="04.18"
APP_BUNDLE="${APP_NAME}.app"
APPLICATIONS_DIR="/Applications"

echo "📱 Installing ${APP_NAME} v${VERSION}..."
echo ""

# Check if app bundle exists
if [[ ! -d "$APP_BUNDLE" ]]; then
    echo "❌ Error: ${APP_BUNDLE} not found."
    echo "Please run './build.sh' first to build the application."
    exit 1
fi

# Check if Applications directory exists and is writable
if [[ ! -d "$APPLICATIONS_DIR" ]]; then
    echo "❌ Error: Applications directory not found at ${APPLICATIONS_DIR}"
    exit 1
fi

if [[ ! -w "$APPLICATIONS_DIR" ]]; then
    echo "⚠️  Applications directory is not writable. Requesting administrator privileges..."
    echo "You may be prompted for your password."
    USE_SUDO=true
else
    USE_SUDO=false
fi

# Remove existing installation if it exists
DEST_APP="${APPLICATIONS_DIR}/${APP_BUNDLE}"
if [[ -d "$DEST_APP" ]]; then
    echo "🗑️  Removing existing installation..."
    if [[ "$USE_SUDO" == "true" ]]; then
        sudo rm -rf "$DEST_APP"
    else
        rm -rf "$DEST_APP"
    fi
    echo "   ✅ Existing installation removed"
fi

# Copy the app bundle to Applications
echo "📁 Copying ${APP_BUNDLE} to Applications..."
if [[ "$USE_SUDO" == "true" ]]; then
    sudo cp -R "$APP_BUNDLE" "$APPLICATIONS_DIR/"
    sudo chown -R root:admin "$DEST_APP"
    sudo chmod -R 755 "$DEST_APP"
else
    cp -R "$APP_BUNDLE" "$APPLICATIONS_DIR/"
fi
echo "   ✅ App copied to Applications"

# Verify the installation
echo ""
echo "🔍 Verifying installation..."

if [[ -d "$DEST_APP" ]]; then
    echo "   ✅ App bundle exists in Applications"
else
    echo "   ❌ Installation failed - app bundle not found in Applications"
    exit 1
fi

if [[ -x "${DEST_APP}/Contents/MacOS/dropbox-s3-sync-wrapper" ]]; then
    echo "   ✅ Main executable is present and executable"
else
    echo "   ❌ Main executable not found or not executable"
    exit 1
fi

# Check for bundled rclone
if [[ -x "${DEST_APP}/Contents/Resources/bin/rclone" ]]; then
    echo "   ✅ Bundled rclone is present"
else
    echo "   ⚠️  Bundled rclone not found - app may require system rclone"
fi

# Get app size
APP_SIZE=$(du -sh "$DEST_APP" | cut -f1)
echo "   📦 App size: ${APP_SIZE}"

echo ""
echo "🎉 Installation completed successfully!"
echo ""
echo "📱 ${APP_NAME} v${VERSION} is now installed in Applications"
echo "🚀 You can now:"
echo "   • Launch from Applications folder in Finder"
echo "   • Launch from Spotlight (Cmd+Space, then type '${APP_NAME}')"
echo "   • Launch from Launchpad"
echo "   • Run: open -a '${APP_NAME}'"
echo ""
echo "The app is completely self-contained and includes all dependencies."
echo ""

# Offer to launch the app
echo "Would you like to launch ${APP_NAME} now? (y/n)"
read -r response
if [[ "$response" =~ ^[Yy]$ ]]; then
    echo "🚀 Launching ${APP_NAME}..."
    open "$DEST_APP"
    echo "   ✅ App launched"
fi

echo ""
echo "Installation complete! 🎉"