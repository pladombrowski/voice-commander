#!/bin/bash
# Voice Commander Installation Script

echo "🎤 Voice Commander - Installation Script"
echo "========================================"

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
required_version="3.8"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" = "$required_version" ]; then
    echo "✅ Python $python_version detected"
else
    echo "❌ Python $python_version detected, but $required_version+ is required"
    exit 1
fi

# Install system dependencies (Linux)
if command -v apt-get &> /dev/null; then
    echo "📦 Installing system dependencies..."
    sudo apt-get update
    sudo apt-get install -y python3-tk portaudio19-dev python3-dev
    echo "✅ System dependencies installed"
elif command -v yum &> /dev/null; then
    echo "📦 Installing system dependencies..."
    sudo yum install -y python3-tk portaudio-devel python3-devel
    echo "✅ System dependencies installed"
elif command -v pacman &> /dev/null; then
    echo "📦 Installing system dependencies..."
    sudo pacman -S --noconfirm python-tk portaudio python-dev
    echo "✅ System dependencies installed"
else
    echo "⚠️  Please install system dependencies manually:"
    echo "   - python3-tk"
    echo "   - portaudio19-dev (or equivalent)"
    echo "   - python3-dev"
fi

# Install Python dependencies
echo "📦 Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Python dependencies installed"
else
    echo "❌ Failed to install Python dependencies"
    exit 1
fi

# Make scripts executable
chmod +x run.py
chmod +x test_setup.py

echo ""
echo "🎉 Installation complete!"
echo ""
echo "To run Voice Commander:"
echo "  python3 run.py"
echo ""
echo "To test the installation:"
echo "  python3 test_setup.py"
echo ""
echo "For offline speech recognition, download a Vosk model:"
echo "  mkdir models"
echo "  cd models"
echo "  wget https://alphacephei.com/vosk/models/vosk-model-small-pt-br-0.3.zip"
echo "  unzip vosk-model-small-pt-br-0.3.zip"
echo ""


