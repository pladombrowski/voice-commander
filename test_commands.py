#!/usr/bin/env python3
"""
Test script for Voice Commander commands
"""

import sys
sys.path.insert(0, 'src')

from actions.action_executor import ActionManager

def test_commands():
    print("🧪 Testing Voice Commander Commands")
    print("=" * 40)
    
    # Initialize action manager
    action_manager = ActionManager()
    
    # Test keyboard actions
    print("\n⌨️  Testing Keyboard Actions:")
    
    # Test Ctrl+C
    print("  - Testing Ctrl+C...")
    ctrl_c_action = {
        "type": "keyboard",
        "keys": ["ctrl", "c"]
    }
    result = action_manager.execute_actions([ctrl_c_action])
    print(f"    Result: {'✅ Success' if result else '❌ Failed'}")
    
    # Test Ctrl+V
    print("  - Testing Ctrl+V...")
    ctrl_v_action = {
        "type": "keyboard", 
        "keys": ["ctrl", "v"]
    }
    result = action_manager.execute_actions([ctrl_v_action])
    print(f"    Result: {'✅ Success' if result else '❌ Failed'}")
    
    # Test application launch
    print("\n🚀 Testing Application Actions:")
    print("  - Testing gnome-terminal launch...")
    app_action = {
        "type": "application",
        "name": "gnome-terminal"
    }
    result = action_manager.execute_actions([app_action])
    print(f"    Result: {'✅ Success' if result else '❌ Failed'}")
    
    print("\n✅ Command testing completed!")
    print("\n💡 Note: Some actions may not work without proper permissions.")
    print("   Try running with: sudo python3 test_commands.py")

if __name__ == "__main__":
    test_commands()
