#!/usr/bin/env python3
"""
Voice Commander - Simple Launcher
Launches the app with web interface only (no speech recognition for now)
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Import and run main application
from main import VoiceCommanderApp

def main():
    """Run Voice Commander with simplified configuration."""
    print("🎤 Voice Commander - Simple Mode")
    print("=" * 40)
    print("Starting with web interface only...")
    print("Speech recognition will be added later.")
    print("=" * 40)
    
    # Create and initialize application
    app = VoiceCommanderApp()
    
    if not app.initialize():
        print("❌ Failed to initialize Voice Commander")
        sys.exit(1)
    
    # Start application
    if not app.start():
        print("❌ Failed to start Voice Commander")
        sys.exit(1)
    
    print("\n🎉 Voice Commander started successfully!")
    print("📱 Web Interface: http://localhost:5000")
    print("🔧 System Tray: Look for the microphone icon")
    print("\nPress Ctrl+C to stop the application")
    
    # Run main loop
    app.run()

if __name__ == "__main__":
    main()


