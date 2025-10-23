"""
Action Executor for Voice Commander
Handles execution of various types of actions triggered by voice commands.
"""

import logging
import subprocess
import time
import platform
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class ActionExecutor(ABC):
    """Abstract base class for action executors."""
    
    @abstractmethod
    def execute(self, action: Dict[str, Any]) -> bool:
        """
        Execute an action.
        
        Args:
            action: Action configuration dictionary
            
        Returns:
            True if executed successfully, False otherwise
        """
        pass


class KeyboardActionExecutor(ActionExecutor):
    """Handles keyboard actions like key presses and text typing."""
    
    def __init__(self):
        self.keyboard = None
        self.controller = None
        self.simple_executor = None
        
        # Try pynput first
        try:
            from pynput import keyboard
            self.keyboard = keyboard
            self.controller = keyboard.Controller()
            logger.info("Using pynput for keyboard control")
        except ImportError:
            logger.warning("pynput not available")
        
        # Try simple executor as fallback
        try:
            from .simple_keyboard import SimpleKeyboardExecutor
            self.simple_executor = SimpleKeyboardExecutor()
            if self.simple_executor.available:
                logger.info("Using xdotool for keyboard control")
        except ImportError:
            logger.warning("Simple keyboard executor not available")
    
    def execute(self, action: Dict[str, Any]) -> bool:
        """Execute keyboard action."""
        # Try simple executor (xdotool) first if available
        if self.simple_executor and self.simple_executor.available:
            result = self._execute_with_simple(action)
            if result:
                return True
            logger.warning("Simple executor failed, trying pynput")
        
        # Fallback to pynput
        if self.controller:
            return self._execute_with_pynput(action)
        
        logger.error("No keyboard controller available")
        return False
    
    def _execute_with_pynput(self, action: Dict[str, Any]) -> bool:
        """Execute using pynput."""
        if not self.controller:
            return False
        
        try:
            action_type = action.get("type", "keyboard")
            if action_type != "keyboard":
                return False
            
            # Handle key combination
            if "keys" in action:
                keys = action["keys"]
                if isinstance(keys, list):
                    # Press all keys simultaneously
                    for key in keys:
                        self.controller.press(key)
                    time.sleep(0.1)  # Small delay
                    for key in reversed(keys):  # Release in reverse order
                        self.controller.release(key)
                else:
                    # Single key
                    self.controller.press(keys)
                    self.controller.release(keys)
            
            # Handle text typing
            elif "text" in action:
                text = action["text"]
                self.controller.type(text)
            
            # Handle key press with delay
            elif "key" in action and "delay" in action:
                key = action["key"]
                delay = action["delay"]
                self.controller.press(key)
                time.sleep(delay)
                self.controller.release(key)
            
            else:
                logger.error(f"Invalid keyboard action: {action}")
                return False
            
            logger.info(f"Executed keyboard action: {action}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to execute keyboard action: {e}")
            return False
    
    def _execute_with_simple(self, action: Dict[str, Any]) -> bool:
        """Execute using simple executor (xdotool)."""
        if not self.simple_executor:
            return False
        
        try:
            action_type = action.get("type", "keyboard")
            if action_type != "keyboard":
                return False
            
            # Handle key combination
            if "keys" in action:
                keys = action["keys"]
                if isinstance(keys, list):
                    return self.simple_executor.execute_key_combination(keys)
                else:
                    return self.simple_executor.execute_single_key(keys)
            
            # Handle text typing
            elif "text" in action:
                text = action["text"]
                return self.simple_executor.type_text(text)
            
            else:
                logger.error(f"Invalid keyboard action: {action}")
                return False
            
        except Exception as e:
            logger.error(f"Failed to execute keyboard action with simple executor: {e}")
            return False


class MouseActionExecutor(ActionExecutor):
    """Handles mouse actions like clicks, moves, and scrolling."""
    
    def __init__(self):
        try:
            from pynput import mouse
            self.mouse = mouse
            self.controller = mouse.Controller()
        except ImportError:
            logger.error("pynput not available for mouse actions")
            self.mouse = None
            self.controller = None
    
    def execute(self, action: Dict[str, Any]) -> bool:
        """Execute mouse action."""
        if not self.controller:
            logger.error("Mouse controller not available")
            return False
        
        try:
            action_type = action.get("type", "mouse")
            if action_type != "mouse":
                return False
            
            # Handle mouse click
            if "click" in action:
                button = action["click"]
                if button == "left":
                    self.controller.click(self.mouse.Button.left)
                elif button == "right":
                    self.controller.click(self.mouse.Button.right)
                elif button == "middle":
                    self.controller.click(self.mouse.Button.middle)
                else:
                    logger.error(f"Invalid mouse button: {button}")
                    return False
            
            # Handle mouse move
            elif "move" in action:
                x, y = action["move"]
                self.controller.position = (x, y)
            
            # Handle mouse scroll
            elif "scroll" in action:
                dx, dy = action["scroll"]
                self.controller.scroll(dx, dy)
            
            # Handle drag
            elif "drag" in action:
                start_pos = action["drag"]["start"]
                end_pos = action["drag"]["end"]
                self.controller.position = start_pos
                self.controller.press(self.mouse.Button.left)
                time.sleep(0.1)
                self.controller.position = end_pos
                self.controller.release(self.mouse.Button.left)
            
            else:
                logger.error(f"Invalid mouse action: {action}")
                return False
            
            logger.info(f"Executed mouse action: {action}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to execute mouse action: {e}")
            return False


class ApplicationActionExecutor(ActionExecutor):
    """Handles application launching and management."""
    
    def execute(self, action: Dict[str, Any]) -> bool:
        """Execute application action."""
        try:
            action_type = action.get("type", "application")
            if action_type != "application":
                return False
            
            # Handle application launch
            if "path" in action:
                app_path = action["path"]
                # Launch application
                subprocess.Popen(app_path, shell=True)
                logger.info(f"Launched application: {app_path}")
                return True
            
            elif "name" in action:
                app_name = action["name"]
                # Try to find and launch application by name
                if self._launch_by_name(app_name):
                    logger.info(f"Launched application by name: {app_name}")
                    return True
                else:
                    logger.error(f"Failed to launch application: {app_name}")
                    return False
            
            else:
                logger.error(f"Invalid application action: {action}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to execute application action: {e}")
            return False
    
    def _launch_by_name(self, app_name: str) -> bool:
        """Try to launch application by name using common commands."""
        try:
            # Common application launchers
            launchers = [
                f"xdg-open {app_name}",  # Linux
                f"start {app_name}",     # Windows
                f"open {app_name}"       # macOS
            ]
            
            for launcher in launchers:
                try:
                    subprocess.Popen(launcher, shell=True)
                    return True
                except:
                    continue
            
            return False
        except Exception:
            return False


class ShellActionExecutor(ActionExecutor):
    """Handles shell command execution."""
    
    def execute(self, action: Dict[str, Any]) -> bool:
        """Execute shell action."""
        try:
            action_type = action.get("type", "shell")
            if action_type != "shell":
                return False
            
            if "command" in action:
                command = action["command"]
                # Execute shell command
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30  # 30 second timeout
                )
                
                if result.returncode == 0:
                    logger.info(f"Executed shell command: {command}")
                    if result.stdout:
                        logger.debug(f"Command output: {result.stdout}")
                    return True
                else:
                    logger.error(f"Shell command failed: {command}, error: {result.stderr}")
                    return False
            else:
                logger.error(f"Invalid shell action: {action}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error(f"Shell command timed out: {action.get('command', '')}")
            return False
        except Exception as e:
            logger.error(f"Failed to execute shell action: {e}")
            return False


class ActionManager:
    """Manages all action executors and coordinates action execution."""
    
    def __init__(self):
        """Initialize action manager with all executors."""
        self.executors = {
            "keyboard": KeyboardActionExecutor(),
            "mouse": MouseActionExecutor(),
            "application": ApplicationActionExecutor(),
            "shell": ShellActionExecutor()
        }
    
    def execute_actions(self, actions: List[Dict[str, Any]]) -> bool:
        """
        Execute a list of actions in sequence.
        
        Args:
            actions: List of action dictionaries
            
        Returns:
            True if all actions executed successfully, False otherwise
        """
        if not actions:
            return True
        
        success = True
        for action in actions:
            action_type = action.get("type")
            if action_type in self.executors:
                if not self.executors[action_type].execute(action):
                    success = False
            else:
                logger.error(f"Unknown action type: {action_type}")
                success = False
        
        return success
    
    def execute_single_action(self, action: Dict[str, Any]) -> bool:
        """
        Execute a single action.
        
        Args:
            action: Action dictionary
            
        Returns:
            True if executed successfully, False otherwise
        """
        return self.execute_actions([action])
    
    def get_supported_action_types(self) -> List[str]:
        """Get list of supported action types."""
        return list(self.executors.keys())
    
    def is_action_type_supported(self, action_type: str) -> bool:
        """Check if an action type is supported."""
        return action_type in self.executors


