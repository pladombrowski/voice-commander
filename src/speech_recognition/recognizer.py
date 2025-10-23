"""
Abstract Speech Recognition Interface
Defines the interface for different speech recognition implementations.
"""

import logging
from abc import ABC, abstractmethod
from typing import Optional, Callable, List

logger = logging.getLogger(__name__)


class SpeechRecognizer(ABC):
    """Abstract base class for speech recognition implementations."""
    
    def __init__(self, language: str = "pt-BR"):
        """
        Initialize the speech recognizer.
        
        Args:
            language: Language code for recognition (e.g., 'pt-BR', 'en-US')
        """
        self.language = language
        self.is_listening = False
        self.callback = None
    
    @abstractmethod
    def start_listening(self, callback: Callable[[str], None]) -> bool:
        """
        Start listening for speech.
        
        Args:
            callback: Function to call when speech is recognized
            
        Returns:
            True if started successfully, False otherwise
        """
        pass
    
    @abstractmethod
    def stop_listening(self) -> bool:
        """
        Stop listening for speech.
        
        Returns:
            True if stopped successfully, False otherwise
        """
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """
        Check if the recognizer is available and properly configured.
        
        Returns:
            True if available, False otherwise
        """
        pass
    
    @abstractmethod
    def get_supported_languages(self) -> List[str]:
        """
        Get list of supported languages.
        
        Returns:
            List of supported language codes
        """
        pass
    
    def set_language(self, language: str) -> bool:
        """
        Set the recognition language.
        
        Args:
            language: Language code
            
        Returns:
            True if language is supported and set, False otherwise
        """
        if language in self.get_supported_languages():
            self.language = language
            return True
        else:
            logger.error(f"Unsupported language: {language}")
            return False
    
    def get_current_language(self) -> str:
        """Get the current recognition language."""
        return self.language


