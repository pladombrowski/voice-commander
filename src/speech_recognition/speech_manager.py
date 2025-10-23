"""
Speech Recognition Manager
Manages different speech recognition implementations and provides a unified interface.
"""

import logging
from typing import Optional, Callable, List

from .recognizer import SpeechRecognizer
from .offline_recognizer import OfflineRecognizer
from .online_recognizer import OnlineRecognizer

logger = logging.getLogger(__name__)


class SpeechManager:
    """Manages speech recognition implementations."""
    
    def __init__(self, language: str = "pt-BR", mode: str = "offline"):
        """
        Initialize speech manager.
        
        Args:
            language: Language code for recognition
            mode: Recognition mode ('offline' or 'online')
        """
        self.language = language
        self.mode = mode
        self.current_recognizer = None
        self.callback = None
        
        # Initialize recognizers
        self.offline_recognizer = OfflineRecognizer(language)
        self.online_recognizer = OnlineRecognizer(language)
        
        # Set initial recognizer
        self._set_recognizer(mode)
    
    def _set_recognizer(self, mode: str) -> bool:
        """
        Set the current recognizer based on mode.
        
        Args:
            mode: Recognition mode ('offline' or 'online')
            
        Returns:
            True if recognizer was set successfully, False otherwise
        """
        if mode == "offline":
            if self.offline_recognizer.is_available():
                self.current_recognizer = self.offline_recognizer
                self.mode = "offline"
                logger.info("Using offline speech recognition")
                return True
            else:
                logger.warning("Offline recognizer not available, falling back to online")
                mode = "online"
        
        if mode == "online":
            if self.online_recognizer.is_available():
                self.current_recognizer = self.online_recognizer
                self.mode = "online"
                logger.info("Using online speech recognition")
                return True
            else:
                logger.warning("Online recognizer not available")
                # Try to fallback to offline if available
                if self.offline_recognizer.is_available():
                    self.current_recognizer = self.offline_recognizer
                    self.mode = "offline"
                    logger.info("Falling back to offline speech recognition")
                    return True
                else:
                    logger.error("No speech recognizers available")
                    return False
        
        return False
    
    def is_available(self) -> bool:
        """Check if any speech recognizer is available."""
        return self.current_recognizer is not None and self.current_recognizer.is_available()
    
    def get_available_modes(self) -> List[str]:
        """Get list of available recognition modes."""
        modes = []
        if self.offline_recognizer.is_available():
            modes.append("offline")
        if self.online_recognizer.is_available():
            modes.append("online")
        return modes
    
    def set_mode(self, mode: str) -> bool:
        """
        Set the recognition mode.
        
        Args:
            mode: Recognition mode ('offline' or 'online')
            
        Returns:
            True if mode was set successfully, False otherwise
        """
        if mode not in ["offline", "online"]:
            logger.error(f"Invalid recognition mode: {mode}")
            return False
        
        # Stop current recognizer if running
        if self.is_listening():
            self.stop_listening()
        
        return self._set_recognizer(mode)
    
    def get_current_mode(self) -> str:
        """Get the current recognition mode."""
        return self.mode
    
    def set_language(self, language: str) -> bool:
        """
        Set the recognition language.
        
        Args:
            language: Language code
            
        Returns:
            True if language was set successfully, False otherwise
        """
        if self.current_recognizer and self.current_recognizer.set_language(language):
            self.language = language
            logger.info(f"Set recognition language to: {language}")
            return True
        else:
            logger.error(f"Failed to set language: {language}")
            return False
    
    def get_current_language(self) -> str:
        """Get the current recognition language."""
        return self.language
    
    def get_supported_languages(self) -> List[str]:
        """Get supported languages for current recognizer."""
        if self.current_recognizer:
            return self.current_recognizer.get_supported_languages()
        return []
    
    def start_listening(self, callback: Callable[[str], None]) -> bool:
        """
        Start listening for speech.
        
        Args:
            callback: Function to call when speech is recognized
            
        Returns:
            True if started successfully, False otherwise
        """
        if not self.is_available():
            logger.error("No speech recognizer available")
            return False
        
        self.callback = callback
        return self.current_recognizer.start_listening(callback)
    
    def stop_listening(self) -> bool:
        """
        Stop listening for speech.
        
        Returns:
            True if stopped successfully, False otherwise
        """
        if self.current_recognizer:
            return self.current_recognizer.stop_listening()
        return True
    
    def is_listening(self) -> bool:
        """Check if currently listening for speech."""
        return (self.current_recognizer and 
                hasattr(self.current_recognizer, 'is_listening') and 
                self.current_recognizer.is_listening)
    
    def recognize_once(self, timeout: float = 5.0) -> Optional[str]:
        """
        Recognize speech once and return the result.
        
        Args:
            timeout: Maximum time to wait for speech
            
        Returns:
            Recognized text or None if no speech detected
        """
        if not self.is_available():
            return None
        
        if hasattr(self.current_recognizer, 'recognize_once'):
            return self.current_recognizer.recognize_once(timeout)
        else:
            logger.warning("Current recognizer does not support single recognition")
            return None


