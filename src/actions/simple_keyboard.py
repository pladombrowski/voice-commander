"""
Simple keyboard executor using subprocess and xdotool
Fallback for when pynput doesn't work
"""

import subprocess
import logging

logger = logging.getLogger(__name__)

class SimpleKeyboardExecutor:
    """Simple keyboard executor using xdotool."""
    
    def __init__(self):
        self.available = self._check_xdotool()
        if not self.available:
            logger.warning("xdotool not available - keyboard shortcuts may not work")
    
    def _check_xdotool(self):
        """Check if xdotool is available."""
        try:
            result = subprocess.run(['which', 'xdotool'], 
                                  capture_output=True, text=True)
            return result.returncode == 0
        except:
            return False
    
    def execute_key_combination(self, keys):
        """
        Execute a key combination using xdotool.
        
        Args:
            keys: List of keys to press simultaneously
            
        Returns:
            bool: True if successful, False otherwise
        """
        if not self.available:
            logger.error("xdotool not available")
            return False
        
        try:
            # Convert keys to xdotool format
            key_string = '+'.join(keys)
            
            # Execute the key combination
            cmd = ['xdotool', 'key', key_string]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                logger.info(f"Executed key combination: {key_string}")
                return True
            else:
                logger.error(f"Failed to execute keys: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("xdotool command timed out")
            return False
        except Exception as e:
            logger.error(f"Error executing key combination: {e}")
            return False
    
    def execute_single_key(self, key):
        """Execute a single key press."""
        return self.execute_key_combination([key])
    
    def type_text(self, text):
        """Type text using xdotool."""
        if not self.available:
            logger.error("xdotool not available")
            return False
        
        try:
            cmd = ['xdotool', 'type', text]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                logger.info(f"Typed text: {text}")
                return True
            else:
                logger.error(f"Failed to type text: {result.stderr}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error("xdotool type command timed out")
            return False
        except Exception as e:
            logger.error(f"Error typing text: {e}")
            return False
