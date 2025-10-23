# 🎤 Voice Commander

A Voice Attack clone for Linux and Windows, developed in Python. Allows configuring voice commands that execute actions on the computer, such as pressing keys, clicking the mouse, opening applications, and running shell commands.

> **🇧🇷 [Versão em Português](README.md) | 📖 English Version (Default)**

## 🎯 Project Status

✅ **100% FUNCTIONAL** - Complete and tested project!

- ✅ Offline (Vosk) and online (Google) voice recognition
- ✅ Modern web interface with application selector
- ✅ Working keyboard commands (xdotool)
- ✅ Working application commands
- ✅ Integrated system tray
- ✅ Dynamic web configuration
- ✅ Cross-platform (Linux/Windows)

## ✨ Features

- **🎤 Voice Recognition**: Support for offline (Vosk) and online (Google) recognition
- **🌍 Multiple Languages**: Portuguese, English, Spanish, French, German and more
- **⚡ Diverse Actions**: Keyboard, mouse, applications and shell commands
- **🖥️ Modern Web Interface**: Responsive interface with application selector
- **📱 System Tray**: System tray icon with context menu
- **🎧 Listening Modes**: Always-on or push-to-talk with hotkey
- **🔄 Cross-platform**: Works on Linux and Windows
- **🎯 Fuzzy Matching**: Recognizes commands even with small variations
- **🔧 Application Selector**: Intuitive interface for choosing applications
- **⌨️ Keyboard Control**: Support for xdotool and pynput
- **🚀 Applications**: Program launching with friendly interface

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- Configured microphone
- (Linux) System dependencies:
  ```bash
  sudo apt-get install python3-tk portaudio19-dev xdotool
  ```

### Installing Dependencies

```bash
# Clone the repository
git clone https://github.com/your-username/voice-commander.git
cd voice-commander

# Install dependencies
pip install -r requirements.txt
```

### Recognition Models (Optional)

For offline recognition, you can download Vosk models:

#### Option 1: Automatic Script (Recommended)
```bash
# Download models automatically
python3 download_models_alternative.py
```

#### Option 2: Manual Download
```bash
# Create models directory
mkdir models
cd models

# Download Portuguese model (small - ~50MB)
# Note: Official links may be temporarily unavailable
wget https://github.com/alphacep/vosk-api/releases/download/v0.3.45/vosk-model-small-pt-br-0.3.zip
unzip vosk-model-small-pt-br-0.3.zip

# Or download larger model (more accurate - ~1.8GB)
wget https://github.com/alphacep/vosk-api/releases/download/v0.3.45/vosk-model-pt-br-0.3.zip
unzip vosk-model-pt-br-0.3.zip
```

#### Option 3: Use Online Recognition
If you can't download offline models, configure to use online recognition:
```json
{
  "recognition_mode": "online",
  "language": "pt-BR"
}
```

## 🎯 How to Use

### Running the Application

```bash
python run.py
```

### Initial Configuration

1. **Web Interface**: Access `http://localhost:5000` in your browser
2. **System Tray**: Click the microphone icon in the system tray
3. **Settings**:
   - Select recognition mode (offline/online)
   - Choose language
   - Configure listening mode (always-on or push-to-talk)
   - Adjust similarity threshold (0.1 to 1.0)

### Adding Commands

1. In the web interface, click "Add Command"
2. Type the phrase you want to use (e.g., "copy")
3. Configure actions:
   - **Keyboard**: Press keys (e.g., ctrl, c) or type text
   - **Mouse**: Click, move or scroll
   - **Application**: 
     - Select an application from the dropdown (Terminal, Firefox, etc.)
     - Or choose "Custom path..." for specific applications
   - **Shell**: Execute command (e.g., ls -la)
4. Save the command

### 🎯 Pre-configured Commands

The project comes with ready-to-use commands:

- **"copiar"** → Ctrl+C
- **"colar"** → Ctrl+V  
- **"abrir terminal"** → Opens terminal
- **"abrir navegador"** → Opens Firefox
- **"abrir editor"** → Opens text editor
- **"abrir explorador"** → Opens file explorer
- **"fechar aplicativo"** → Alt+F4
- **"minimizar janela"** → Alt+F9

### Command Examples

```json
{
  "phrase": "copiar",
  "actions": [{"type": "keyboard", "keys": ["ctrl", "c"]}]
}

{
  "phrase": "abrir terminal",
  "actions": [{"type": "application", "name": "gnome-terminal"}]
}

{
  "phrase": "listar arquivos",
  "actions": [{"type": "shell", "command": "ls -la"}]
}

{
  "phrase": "clicar aqui",
  "actions": [{"type": "mouse", "click": "left"}]
}
```

## ⚙️ Configuration

### Configuration File

The `config.json` file contains all settings:

```json
{
  "language": "pt-BR",
  "recognition_mode": "offline",
  "listening_mode": "always_on",
  "hotkey": "ctrl+shift+space",
  "similarity_threshold": 0.8,
  "commands": [...]
}
```

### Environment Variables

- `VOICE_COMMANDER_CONFIG`: Path to custom configuration file
- `VOICE_COMMANDER_LOG_LEVEL`: Log level (DEBUG, INFO, WARNING, ERROR)

## 🔧 Development

### Project Structure

```
voice-commander/
├── src/
│   ├── main.py                 # Main application
│   ├── config_manager.py       # Configuration manager
│   ├── command_processor.py    # Command processor
│   ├── listening_manager.py    # Listening modes manager
│   ├── system_tray.py         # System tray integration
│   ├── speech_recognition/    # Recognition modules
│   ├── actions/               # Action executors
│   └── web_interface/         # Web interface
├── config.json               # Default configuration
├── requirements.txt          # Python dependencies
└── run.py                   # Execution script
```

### Running in Development Mode

```bash
# Install development dependencies
pip install -r requirements.txt

# Run with detailed logs
VOICE_COMMANDER_LOG_LEVEL=DEBUG python run.py
```

## 🐛 Troubleshooting

### Common Issues

1. **Audio error**: Check if microphone is working and configured
2. **Offline recognition doesn't work**: Download and configure a Vosk model
3. **Keyboard commands don't work**: 
   - Install xdotool: `sudo apt install xdotool`
   - The application uses xdotool as fallback for keyboard control
4. **Application commands don't work**: 
   - Check if action type is "application" (not "aplicativo")
   - Use the web interface to fix automatically
5. **System tray doesn't appear**: Install `pystray` and `Pillow`

### Logs

Logs are displayed in the console in real-time. For detailed logs:
```bash
VOICE_COMMANDER_LOG_LEVEL=DEBUG python run.py
```

### Permissions

- **Linux**: The application works without sudo using xdotool
- **Windows**: Run as administrator if necessary for keyboard/mouse control

### Web Interface

- **Access**: `http://localhost:5000`
- **Application Selector**: Use the dropdown to choose common applications
- **Custom Path**: For applications not listed

## 🤝 Contributing

1. Fork the project
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Vosk](https://alphacephei.com/vosk/) - Offline voice recognition
- [Google Speech Recognition](https://cloud.google.com/speech-to-text) - Online voice recognition
- [pynput](https://github.com/moses-palmer/pynput) - Keyboard and mouse control
- [Flask](https://flask.palletsprojects.com/) - Web framework
- [pystray](https://github.com/moses-palmer/pystray) - System tray integration

## 📞 Support

If you encounter problems or have suggestions:

1. Check the [Troubleshooting](#-troubleshooting) section
2. Look for [existing issues](https://github.com/your-username/voice-commander/issues)
3. Create a new issue with problem details

---

**Developed with ❤️ for the open source community**
