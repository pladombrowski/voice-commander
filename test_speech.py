#!/usr/bin/env python3
"""
Test script for speech recognition
"""

import sys
sys.path.insert(0, 'src')

try:
    import speech_recognition as sr
    print("✅ SpeechRecognition imported successfully")
    
    # Test recognizer creation
    recognizer = sr.Recognizer()
    print("✅ Recognizer created successfully")
    
    # Test microphone
    microphone = sr.Microphone()
    print("✅ Microphone created successfully")
    
    print("\n🎤 Speech recognition is working!")
    print("You can now use the Voice Commander app.")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Try: pip install SpeechRecognition")
except Exception as e:
    print(f"❌ Error: {e}")
