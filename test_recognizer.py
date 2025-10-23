#!/usr/bin/env python3
"""
Test script for speech recognizers
"""

import sys
sys.path.insert(0, 'src')

from speech_recognition.offline_recognizer import OfflineRecognizer
from speech_recognition.online_recognizer import OnlineRecognizer
from speech_recognition.speech_manager import SpeechManager

def test_recognizers():
    print("🔍 Testing Speech Recognizers")
    print("=" * 40)
    
    # Test offline recognizer
    print("\n📱 Testing Offline Recognizer:")
    offline = OfflineRecognizer("pt-BR")
    print(f"  - Available: {offline.is_available()}")
    print(f"  - Model path: {getattr(offline, 'model_path', 'None')}")
    print(f"  - Model loaded: {offline.model is not None}")
    
    # Test online recognizer
    print("\n🌐 Testing Online Recognizer:")
    online = OnlineRecognizer("pt-BR")
    print(f"  - Available: {online.is_available()}")
    
    # Test speech manager
    print("\n🎤 Testing Speech Manager:")
    manager = SpeechManager("pt-BR", "offline")
    print(f"  - Available: {manager.is_available()}")
    print(f"  - Current mode: {manager.get_current_mode()}")
    print(f"  - Available modes: {manager.get_available_modes()}")
    
    print("\n✅ Test completed!")

if __name__ == "__main__":
    test_recognizers()
