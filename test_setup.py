#!/usr/bin/env python3
"""
Voice Commander Setup Test
Test script to verify installation and dependencies.
"""

import sys
import importlib
from pathlib import Path

def test_import(module_name, package_name=None):
    """Test if a module can be imported."""
    try:
        if package_name:
            importlib.import_module(module_name, package_name)
        else:
            importlib.import_module(module_name)
        print(f"✅ {module_name}")
        return True
    except ImportError as e:
        print(f"❌ {module_name}: {e}")
        return False

def main():
    """Run setup tests."""
    print("🎤 Voice Commander - Setup Test")
    print("=" * 40)
    
    # Test Python version
    python_version = sys.version_info
    if python_version >= (3, 8):
        print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
    else:
        print(f"❌ Python {python_version.major}.{python_version.minor}.{python_version.micro} (requires 3.8+)")
        return False
    
    print("\n📦 Testing Dependencies:")
    print("-" * 25)
    
    # Core dependencies
    dependencies = [
        "flask",
        "pynput",
        "pystray",
        "PIL",  # Pillow
        "fuzzywuzzy",
        "Levenshtein",
        "psutil"
    ]
    
    # Optional dependencies
    optional_deps = [
        ("vosk", "Offline speech recognition"),
        ("speech_recognition", "Online speech recognition"),
        ("pyaudio", "Audio input"),
        ("sounddevice", "Audio input alternative"),
        ("keyboard", "Hotkey detection")
    ]
    
    # Test optional dependencies safely
    for dep, description in optional_deps:
        try:
            if test_import(dep):
                print(f"  ✅ {dep} - {description}")
            else:
                print(f"  ⚠️  {dep} - {description} (optional)")
        except Exception as e:
            print(f"  ⚠️  {dep} - {description} (optional, error: {e})")
    
    all_good = True
    
    for dep in dependencies:
        if not test_import(dep):
            all_good = False
    
    print("\n🔧 Optional Dependencies:")
    print("-" * 30)
    
    print("\n📁 Testing Project Structure:")
    print("-" * 30)
    
    # Test project structure
    project_files = [
        "src/main.py",
        "src/config_manager.py",
        "src/command_processor.py",
        "src/listening_manager.py",
        "src/system_tray.py",
        "src/speech_recognition/recognizer.py",
        "src/speech_recognition/offline_recognizer.py",
        "src/speech_recognition/online_recognizer.py",
        "src/speech_recognition/speech_manager.py",
        "src/actions/action_executor.py",
        "src/web_interface/server.py",
        "config.json",
        "requirements.txt"
    ]
    
    for file_path in project_files:
        if Path(file_path).exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ {file_path}")
            all_good = False
    
    print("\n🎯 Testing Application Import:")
    print("-" * 30)
    
    # Test if main application can be imported
    try:
        sys.path.insert(0, str(Path("src")))
        from main import VoiceCommanderApp
        print("✅ Main application imports successfully")
    except Exception as e:
        print(f"❌ Main application import failed: {e}")
        all_good = False
    
    print("\n" + "=" * 40)
    
    if all_good:
        print("🎉 Setup test passed! Voice Commander should work correctly.")
        print("\nTo run Voice Commander:")
        print("  python run.py")
    else:
        print("⚠️  Setup test completed with issues.")
        print("Some features may not work correctly.")
        print("\nTo install missing dependencies:")
        print("  pip install -r requirements.txt")
    
    return all_good

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
