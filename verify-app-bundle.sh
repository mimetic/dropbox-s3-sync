#!/bin/bash

echo "🔍 Verifying Dropbox S3 Sync App Bundle..."
echo ""

# Check app bundle structure
echo "1. App bundle structure:"
if [[ -d "Dropbox S3 Sync.app" ]]; then
    echo "   ✅ App bundle exists"
else
    echo "   ❌ App bundle missing"
    exit 1
fi

if [[ -f "Dropbox S3 Sync.app/Contents/Info.plist" ]]; then
    echo "   ✅ Info.plist exists"
else
    echo "   ❌ Info.plist missing"
fi

if [[ -x "Dropbox S3 Sync.app/Contents/MacOS/dropbox-s3-sync" ]]; then
    echo "   ✅ Executable script exists and is executable"
else
    echo "   ❌ Executable script missing or not executable"
fi

if [[ -f "Dropbox S3 Sync.app/Contents/Resources/icon.png" ]]; then
    echo "   ✅ Icon exists"
else
    echo "   ❌ Icon missing"
fi

echo ""
echo "2. Dependencies check:"

# Check Python
if command -v python3 >/dev/null 2>&1; then
    echo "   ✅ Python 3 available: $(python3 --version)"
elif command -v python >/dev/null 2>&1; then
    echo "   ✅ Python available: $(python --version)"
else
    echo "   ❌ Python not found"
fi

# Check rclone
if command -v rclone >/dev/null 2>&1; then
    echo "   ✅ rclone available: $(rclone --version | head -1)"
else
    echo "   ❌ rclone not found"
fi

echo ""
echo "3. App files check:"

if [[ -f "main.py" ]]; then
    echo "   ✅ main.py exists"
    VERSION=$(grep "Version:" main.py | head -1 | cut -d: -f2 | tr -d ' ')
    echo "      Version: $VERSION"
else
    echo "   ❌ main.py missing"
fi

if [[ -d "src" ]]; then
    echo "   ✅ src directory exists"
    echo "      Files: $(find src -name '*.py' | wc -l | tr -d ' ') Python files"
else
    echo "   ❌ src directory missing"
fi

echo ""
echo "4. Bundle info:"
if [[ -f "Dropbox S3 Sync.app/Contents/Info.plist" ]]; then
    VERSION=$(plutil -p "Dropbox S3 Sync.app/Contents/Info.plist" | grep CFBundleShortVersionString | cut -d'"' -f4)
    echo "   Bundle Version: $VERSION"
    NAME=$(plutil -p "Dropbox S3 Sync.app/Contents/Info.plist" | grep CFBundleDisplayName | cut -d'"' -f4)
    echo "   Bundle Name: $NAME"
fi

echo ""
echo "✅ App bundle verification complete!"
echo ""
echo "To launch the app:"
echo "   • Double-click 'Dropbox S3 Sync.app' in Finder"
echo "   • Or run: open 'Dropbox S3 Sync.app'"
