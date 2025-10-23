"""
Linux-specific keyboard actions using subprocess
Alternative to pynput for better Linux compatibility
"""

import subprocess
import time
import logging

logger = logging.getLogger(__name__)

class LinuxKeyboardExecutor:
    """Linux keyboard executor using subprocess and xdotool."""
    
    def __init__(self):
        self.xdotool_available = self._check_xdotool()
        if not self.xdotool_available:
            logger.warning("xdotool not available, keyboard shortcuts may not work")
    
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
        """
        if not self.xdotool_available:
            logger.error("xdotool not available")
            return False
        
        try:
            # Convert keys to xdotool format
            key_string = '+'.join(keys)
            
            # Execute the key combination
            cmd = ['xdotool', 'key', key_string]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Executed key combination: {key_string}")
                return True
            else:
                logger.error(f"Failed to execute keys: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error executing key combination: {e}")
            return False
    
    def execute_single_key(self, key):
        """
        Execute a single key press.
        
        Args:
            key: Key to press
        """
        return self.execute_key_combination([key])
    
    def type_text(self, text):
        """
        Type text using xdotool.
        
        Args:
            text: Text to type
        """
        if not self.xdotool_available:
            logger.error("xdotool not available")
            return False
        
        try:
            # Use xdotool to type text
            cmd = ['xdotool', 'type', text]
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Typed text: {text}")
                return True
            else:
                logger.error(f"Failed to type text: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error typing text: {e}")
            return False

# Alternative keyboard executor using subprocess and xev
class SubprocessKeyboardExecutor:
    """Alternative keyboard executor using subprocess."""
    
    def __init__(self):
        self.available = self._check_alternatives()
    
    def _check_alternatives(self):
        """Check for alternative keyboard methods."""
        alternatives = ['xdotool', 'xte', 'xinput']
        for alt in alternatives:
            try:
                result = subprocess.run(['which', alt], 
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    logger.info(f"Found alternative: {alt}")
                    return True
            except:
                continue
        return False
    
    def execute_key_combination(self, keys):
        """Execute key combination using available method."""
        if not self.available:
            logger.error("No keyboard alternatives available")
            return False
        
        # Try xdotool first
        try:
            key_string = '+'.join(keys)
            cmd = ['xdotool', 'key', key_string]
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                return True
        except:
            pass
        
        # Try xte as fallback
        try:
            key_string = '+'.join(keys)
            cmd = ['xte', f'key {key_string}']
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                return True
        except:
            pass
        
        logger.error("All keyboard methods failed")
        return False
