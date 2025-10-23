"""
Listening Manager for Voice Commander
Handles different listening modes and hotkey detection.
"""

import logging
import threading
import time
from typing import Optional, Callable
from enum import Enum

try:
    import keyboard
    KEYBOARD_AVAILABLE = True
except ImportError:
    KEYBOARD_AVAILABLE = False

from config_manager import ConfigManager
from speech_recognition.speech_manager import SpeechManager

logger = logging.getLogger(__name__)


class ListeningMode(Enum):
    """Listening mode enumeration."""
    STOPPED = "stopped"
    ALWAYS_ON = "always_on"
    PUSH_TO_TALK = "push_to_talk"


class ListeningManager:
    """Manages listening modes and hotkey detection."""
    
    def __init__(self, config_manager: ConfigManager, speech_manager: SpeechManager):
        """
        Initialize listening manager.
        
        Args:
            config_manager: Configuration manager instance
            speech_manager: Speech manager instance
        """
        self.config_manager = config_manager
        self.speech_manager = speech_manager
        self.current_mode = ListeningMode.STOPPED
        self.is_listening = False
        self.hotkey_thread = None
        self.hotkey_callback = None
        self.speech_callback = None
        self.stop_event = threading.Event()
        
        # Load configuration
        self._load_config()
    
    def _load_config(self):
        """Load configuration from config manager."""
        self.listening_mode = self.config_manager.get_listening_mode()
        self.hotkey = self.config_manager.get_hotkey()
        self.language = self.config_manager.get_language()
        self.recognition_mode = self.config_manager.get_recognition_mode()
    
    def set_speech_callback(self, callback: Callable[[str], None]):
        """
        Set the callback for recognized speech.
        
        Args:
            callback: Function to call when speech is recognized
        """
        self.speech_callback = callback
    
    def start_listening(self, mode: Optional[str] = None) -> bool:
        """
        Start listening for speech.
        
        Args:
            mode: Listening mode ('always_on' or 'push_to_talk')
            
        Returns:
            True if started successfully, False otherwise
        """
        if mode:
            self.listening_mode = mode
            self.config_manager.set_listening_mode(mode)
        
        if self.is_listening:
            logger.warning("Already listening")
            return True
        
        try:
            # Set up speech recognition
            if not self.speech_manager.set_language(self.language):
                logger.error(f"Failed to set language: {self.language}")
                return False
            
            if not self.speech_manager.set_mode(self.recognition_mode):
                logger.error(f"Failed to set recognition mode: {self.recognition_mode}")
                return False
            
            # Start listening based on mode
            if self.listening_mode == "always_on":
                return self._start_always_on()
            elif self.listening_mode == "push_to_talk":
                return self._start_push_to_talk()
            else:
                logger.error(f"Unknown listening mode: {self.listening_mode}")
                return False
                
        except Exception as e:
            logger.error(f"Failed to start listening: {e}")
            return False
    
    def stop_listening(self) -> bool:
        """
        Stop listening for speech.
        
        Returns:
            True if stopped successfully, False otherwise
        """
        if not self.is_listening:
            return True
        
        try:
            self.is_listening = False
            self.current_mode = ListeningMode.STOPPED
            self.stop_event.set()
            
            # Stop speech recognition
            self.speech_manager.stop_listening()
            
            # Stop hotkey detection
            if self.hotkey_thread and self.hotkey_thread.is_alive():
                self.hotkey_thread.join(timeout=1.0)
            
            logger.info("Stopped listening")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop listening: {e}")
            return False
    
    def pause_listening(self) -> bool:
        """
        Pause listening temporarily.
        
        Returns:
            True if paused successfully, False otherwise
        """
        if not self.is_listening:
            return True
        
        try:
            self.speech_manager.stop_listening()
            self.current_mode = ListeningMode.STOPPED
            logger.info("Paused listening")
            return True
            
        except Exception as e:
            logger.error(f"Failed to pause listening: {e}")
            return False
    
    def resume_listening(self) -> bool:
        """
        Resume listening.
        
        Returns:
            True if resumed successfully, False otherwise
        """
        if self.is_listening and self.current_mode == ListeningMode.STOPPED:
            try:
                if self.listening_mode == "always_on":
                    return self._start_always_on()
                elif self.listening_mode == "push_to_talk":
                    return self._start_push_to_talk()
            except Exception as e:
                logger.error(f"Failed to resume listening: {e}")
                return False
        
        return True
    
    def _start_always_on(self) -> bool:
        """Start always-on listening mode."""
        try:
            if not self.speech_manager.start_listening(self._on_speech_recognized):
                logger.error("Failed to start speech recognition")
                return False
            
            self.is_listening = True
            self.current_mode = ListeningMode.ALWAYS_ON
            logger.info("Started always-on listening")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start always-on listening: {e}")
            return False
    
    def _start_push_to_talk(self) -> bool:
        """Start push-to-talk listening mode."""
        if not KEYBOARD_AVAILABLE:
            logger.error("Keyboard module not available for push-to-talk")
            return False
        
        try:
            # Start hotkey detection in separate thread
            self.stop_event.clear()
            self.hotkey_thread = threading.Thread(target=self._hotkey_loop, daemon=True)
            self.hotkey_thread.start()
            
            self.is_listening = True
            self.current_mode = ListeningMode.PUSH_TO_TALK
            logger.info(f"Started push-to-talk listening with hotkey: {self.hotkey}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start push-to-talk listening: {e}")
            return False
    
    def _hotkey_loop(self):
        """Hotkey detection loop for push-to-talk mode."""
        try:
            # Register hotkey
            keyboard.add_hotkey(self.hotkey, self._on_hotkey_pressed, suppress=False)
            
            # Wait for stop event
            while not self.stop_event.is_set():
                time.sleep(0.1)
            
            # Unregister hotkey
            keyboard.remove_hotkey(self.hotkey)
            
        except Exception as e:
            logger.error(f"Hotkey detection error: {e}")
    
    def _on_hotkey_pressed(self):
        """Handle hotkey press for push-to-talk."""
        try:
            logger.debug("Hotkey pressed - starting speech recognition")
            
            # Start speech recognition temporarily
            if self.speech_manager.start_listening(self._on_speech_recognized):
                # Wait for recognition to complete or timeout
                time.sleep(2)  # Adjust timeout as needed
                self.speech_manager.stop_listening()
            
        except Exception as e:
            logger.error(f"Error handling hotkey press: {e}")
    
    def _on_speech_recognized(self, text: str):
        """Handle recognized speech."""
        try:
            if text and text.strip() and self.speech_callback:
                logger.info(f"Speech recognized: {text}")
                self.speech_callback(text)
        except Exception as e:
            logger.error(f"Error handling recognized speech: {e}")
    
    def set_hotkey(self, hotkey: str) -> bool:
        """
        Set the push-to-talk hotkey.
        
        Args:
            hotkey: Hotkey combination (e.g., 'ctrl+shift+space')
            
        Returns:
            True if set successfully, False otherwise
        """
        if not KEYBOARD_AVAILABLE:
            logger.error("Keyboard module not available")
            return False
        
        try:
            # Test the hotkey format
            keyboard.parse_hotkey(hotkey)
            
            self.hotkey = hotkey
            self.config_manager.set_hotkey(hotkey)
            logger.info(f"Set hotkey to: {hotkey}")
            return True
            
        except Exception as e:
            logger.error(f"Invalid hotkey format: {hotkey}, error: {e}")
            return False
    
    def get_current_mode(self) -> str:
        """Get the current listening mode."""
        return self.current_mode.value
    
    def is_listening_active(self) -> bool:
        """Check if currently listening for speech."""
        return self.is_listening and self.current_mode != ListeningMode.STOPPED
    
    def get_hotkey(self) -> str:
        """Get the current hotkey."""
        return self.hotkey
    
    def reload_config(self):
        """Reload configuration from config manager."""
        self._load_config()
        logger.info("Reloaded listening configuration")
    
    def get_status(self) -> dict:
        """Get current status information."""
        return {
            "mode": self.current_mode.value,
            "is_listening": self.is_listening,
            "listening_mode": self.listening_mode,
            "hotkey": self.hotkey,
            "language": self.language,
            "recognition_mode": self.recognition_mode,
            "keyboard_available": KEYBOARD_AVAILABLE
        }
