#!/usr/bin/env python3
"""
Script to fix keyboard permissions for Voice Commander
"""

import subprocess
import os
import sys

def check_permissions():
    """Check current user permissions."""
    print("🔍 Checking Voice Commander Permissions")
    print("=" * 40)
    
    # Check if user is in input group
    try:
        result = subprocess.run(['groups'], capture_output=True, text=True)
        groups = result.stdout.strip()
        print(f"📋 Current groups: {groups}")
        
        if 'input' in groups:
            print("✅ User is in 'input' group")
        else:
            print("❌ User is NOT in 'input' group")
            
    except Exception as e:
        print(f"❌ Error checking groups: {e}")
    
    # Check if running as root
    if os.geteuid() == 0:
        print("⚠️  Running as root (not recommended)")
    else:
        print("✅ Running as regular user")
    
    # Check X11 permissions
    display = os.environ.get('DISPLAY')
    if display:
        print(f"🖥️  X11 Display: {display}")
    else:
        print("❌ No X11 display found")

def suggest_solutions():
    """Suggest solutions for keyboard issues."""
    print("\n💡 Solutions for Keyboard Issues:")
    print("=" * 40)
    
    print("\n1️⃣ **Run with sudo (Quick fix):**")
    print("   sudo python3 run.py")
    print("   ⚠️  Not recommended for security reasons")
    
    print("\n2️⃣ **Use alternative keyboard method:**")
    print("   - Use xdotool instead of pynput")
    print("   - Install: sudo apt install xdotool")
    print("   - More reliable for Linux")
    
    print("\n3️⃣ **Configure X11 permissions:**")
    print("   - Add to ~/.bashrc:")
    print("     export DISPLAY=:0")
    print("   - Restart session")
    
    print("\n4️⃣ **Use application commands instead:**")
    print("   - Configure commands that don't need keyboard")
    print("   - Use 'abrir aplicativo' instead of Ctrl+C")
    
    print("\n5️⃣ **Test with simple commands:**")
    print("   - Try 'abrir terminal' (works)")
    print("   - Try 'abrir navegador' (works)")
    print("   - Avoid keyboard shortcuts for now")

def main():
    check_permissions()
    suggest_solutions()
    
    print("\n🎯 **Recommended Next Steps:**")
    print("1. Try running: sudo python3 run.py")
    print("2. Test voice commands that work (applications)")
    print("3. Use web interface to configure new commands")
    print("4. Consider xdotool for keyboard shortcuts")

if __name__ == "__main__":
    main()
