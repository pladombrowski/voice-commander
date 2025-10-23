#!/usr/bin/env python3
"""
Voice Commander Launcher Script
Simple launcher for the Voice Commander application.
"""

import sys
import os
from pathlib import Path

# Add src directory to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Import and run main application
from main import main

if __name__ == "__main__":
    main()


