#!/bin/bash
# Install xdotool for better keyboard control on Linux

echo "🔧 Installing xdotool for Voice Commander"
echo "=========================================="

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo "❌ This script is for Linux only"
    exit 1
fi

# Check if running as root
if [[ $EUID -eq 0 ]]; then
    echo "⚠️  Running as root - this is not recommended"
    echo "   Please run as regular user and enter password when prompted"
fi

echo "📦 Installing xdotool..."

# Try different package managers
if command -v apt-get &> /dev/null; then
    echo "   Using apt-get..."
    sudo apt-get update
    sudo apt-get install -y xdotool
elif command -v yum &> /dev/null; then
    echo "   Using yum..."
    sudo yum install -y xdotool
elif command -v pacman &> /dev/null; then
    echo "   Using pacman..."
    sudo pacman -S xdotool
elif command -v dnf &> /dev/null; then
    echo "   Using dnf..."
    sudo dnf install -y xdotool
else
    echo "❌ Package manager not supported"
    echo "   Please install xdotool manually:"
    echo "   - Ubuntu/Debian: sudo apt install xdotool"
    echo "   - CentOS/RHEL: sudo yum install xdotool"
    echo "   - Arch: sudo pacman -S xdotool"
    exit 1
fi

# Test installation
echo ""
echo "🧪 Testing xdotool installation..."
if command -v xdotool &> /dev/null; then
    echo "✅ xdotool installed successfully"
    
    # Test basic functionality
    echo "   Testing key simulation..."
    xdotool key --delay 100 ctrl+c
    if [ $? -eq 0 ]; then
        echo "✅ xdotool keyboard simulation working"
    else
        echo "⚠️  xdotool installed but keyboard simulation may not work"
        echo "   This is normal if no window is focused"
    fi
else
    echo "❌ xdotool installation failed"
    exit 1
fi

echo ""
echo "🎉 Installation complete!"
echo ""
echo "💡 Now you can:"
echo "   1. Run: python3 run.py"
echo "   2. Test voice commands with keyboard shortcuts"
echo "   3. Use 'copiar o texto' and 'colar o texto' commands"
echo ""
echo "🔧 If keyboard shortcuts still don't work:"
echo "   - Make sure a window is focused when testing"
echo "   - Try running the app in a terminal window"
echo "   - Check that your desktop environment supports xdotool"
