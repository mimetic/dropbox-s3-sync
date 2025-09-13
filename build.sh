#!/bin/bash

# Dropbox S3 Sync Build Script
# Version: 04.18
# Creates a self-contained macOS application bundle

set -e

APP_NAME="Dropbox S3 Sync"
VERSION="04.18"
BUNDLE_ID="com.local.dropbox-s3-sync"

echo "🚀 Building ${APP_NAME} v${VERSION}..."
echo ""

# Check if we're in the right directory
if [[ ! -f "main.py" ]]; then
    echo "❌ Error: main.py not found. Please run this script from the project root."
    exit 1
fi

# Check dependencies
echo "1️⃣  Checking build dependencies..."

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not found."
    exit 1
fi
echo "   ✅ Python 3: $(python3 --version)"

# Check/install PyInstaller
if ! python3 -c "import PyInstaller" 2>/dev/null; then
    echo "   📦 Installing PyInstaller..."
    python3 -m pip install --user pyinstaller
fi
echo "   ✅ PyInstaller available"

# Check rclone
if ! command -v rclone &> /dev/null; then
    echo "❌ rclone is required but not found. Install with: brew install rclone"
    exit 1
fi
echo "   ✅ rclone: $(rclone --version | head -1)"

# Clean previous builds
echo ""
echo "2️⃣  Cleaning previous builds..."
rm -rf build/ dist/ "Dropbox S3 Sync-pyinstaller.app"
echo "   ✅ Cleaned build directories"

# Install Python dependencies
echo ""
echo "3️⃣  Installing Python dependencies..."
python3 -m pip install --user -r requirements.txt
echo "   ✅ Dependencies installed"

# Create icon if it doesn't exist
if [[ ! -f "icon.png" ]]; then
    echo ""
    echo "4️⃣  Creating default icon..."
    # Use the existing icon from the app bundle if available
    if [[ -f "Dropbox S3 Sync.app/Contents/Resources/icon.png" ]]; then
        cp "Dropbox S3 Sync.app/Contents/Resources/icon.png" ./
    else
        # Create a simple placeholder icon (you can replace this with a real icon later)
        echo "   ⚠️  No icon found - app will use default icon"
    fi
fi

# Build with PyInstaller
echo ""
echo "5️⃣  Building application with PyInstaller..."
python3 -m PyInstaller dropbox-s3-sync.spec --clean --noconfirm
echo "   ✅ PyInstaller build complete"

# The PyInstaller-built app will be in dist/
PYINSTALLER_APP="dist/Dropbox S3 Sync.app"

if [[ ! -d "$PYINSTALLER_APP" ]]; then
    echo "❌ PyInstaller build failed - app bundle not found"
    exit 1
fi

echo ""
echo "6️⃣  Enhancing app bundle with rclone..."

# Create a bin directory inside the app bundle for rclone
mkdir -p "$PYINSTALLER_APP/Contents/Resources/bin"

# Copy rclone binary
RCLONE_PATH=$(which rclone)
cp "$RCLONE_PATH" "$PYINSTALLER_APP/Contents/Resources/bin/"
echo "   ✅ rclone binary bundled"

# Create a wrapper script that uses the bundled rclone
cat > "$PYINSTALLER_APP/Contents/MacOS/dropbox-s3-sync-wrapper" << 'EOF'
#!/bin/bash

# Dropbox S3 Sync Wrapper Script
# Version: 04.18

# Get the app bundle directory
BUNDLE_DIR="$(dirname "$(dirname "$0")")"
RESOURCES_DIR="$BUNDLE_DIR/Resources"

# Add bundled rclone to PATH
export PATH="$RESOURCES_DIR/bin:$PATH"

# Execute the main application
exec "$BUNDLE_DIR/MacOS/dropbox-s3-sync" "$@"
EOF

chmod +x "$PYINSTALLER_APP/Contents/MacOS/dropbox-s3-sync-wrapper"

# Update Info.plist to use the wrapper
python3 << EOF
import plistlib

plist_path = "${PYINSTALLER_APP}/Contents/Info.plist"
with open(plist_path, 'rb') as f:
    plist = plistlib.load(f)

# Update the executable to use our wrapper
plist['CFBundleExecutable'] = 'dropbox-s3-sync-wrapper'

with open(plist_path, 'wb') as f:
    plistlib.dump(plist, f)
EOF

echo "   ✅ App bundle enhanced with wrapper script"

# Copy any additional resources
if [[ -f "README.md" ]]; then
    cp "README.md" "$PYINSTALLER_APP/Contents/Resources/"
fi

# Set proper permissions
echo ""
echo "7️⃣  Setting permissions..."
chmod -R 755 "$PYINSTALLER_APP"
chmod +x "$PYINSTALLER_APP/Contents/MacOS/"*
echo "   ✅ Permissions set"

# Remove old app bundle and replace with new one
echo ""
echo "8️⃣  Finalizing app bundle..."
if [[ -d "Dropbox S3 Sync.app" ]]; then
    rm -rf "Dropbox S3 Sync.app"
fi
mv "$PYINSTALLER_APP" "./Dropbox S3 Sync.app"
echo "   ✅ App bundle finalized"

# Clean up build artifacts
rm -rf build/ dist/

echo ""
echo "🎉 Build completed successfully!"
echo ""
echo "📱 App bundle: ${APP_NAME}.app"
echo "📦 Version: ${VERSION}"
echo "💾 Size: $(du -sh "${APP_NAME}.app" | cut -f1)"
echo ""
echo "The app is now self-contained and includes:"
echo "   • Python interpreter and all dependencies"
echo "   • rclone binary"
echo "   • All application code and resources"
echo ""
echo "To install to Applications folder:"
echo "   ./install.sh"
echo ""
echo "To test the app:"
echo "   open '${APP_NAME}.app'"