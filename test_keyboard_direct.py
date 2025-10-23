#!/usr/bin/env python3
"""
Test keyboard commands directly
"""

import sys
sys.path.insert(0, 'src')

from actions.action_executor import ActionManager

def test_keyboard_commands():
    print("🧪 Testing Keyboard Commands Directly")
    print("=" * 40)
    
    # Initialize action manager
    action_manager = ActionManager()
    
    # Test Ctrl+C action
    print("\n⌨️  Testing Ctrl+C:")
    ctrl_c_action = {
        "type": "keyboard",
        "keys": ["ctrl", "c"]
    }
    
    print("  - Action:", ctrl_c_action)
    result = action_manager.execute_actions([ctrl_c_action])
    print(f"  - Result: {'✅ Success' if result else '❌ Failed'}")
    
    # Test Ctrl+V action
    print("\n⌨️  Testing Ctrl+V:")
    ctrl_v_action = {
        "type": "keyboard", 
        "keys": ["ctrl", "v"]
    }
    
    print("  - Action:", ctrl_v_action)
    result = action_manager.execute_actions([ctrl_v_action])
    print(f"  - Result: {'✅ Success' if result else '❌ Failed'}")
    
    print("\n💡 Note: Make sure you have text selected for Ctrl+C to work")
    print("   Try selecting some text in a text editor first!")

if __name__ == "__main__":
    test_keyboard_commands()
