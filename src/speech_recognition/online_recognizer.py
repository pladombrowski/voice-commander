"""
Online Speech Recognition using Google Speech API
Provides online speech recognition capabilities.
"""

import logging
import threading
import time
from typing import List, Callable, Optional

try:
    import speech_recognition as sr
    import pyaudio
    ONLINE_AVAILABLE = True
except ImportError:
    ONLINE_AVAILABLE = False
    sr = None

from .recognizer import SpeechRecognizer

logger = logging.getLogger(__name__)


class OnlineRecognizer(SpeechRecognizer):
    """Online speech recognition using Google Speech API."""
    
    def __init__(self, language: str = "pt-BR", api_key: Optional[str] = None):
        """
        Initialize online recognizer.
        
        Args:
            language: Language code
            api_key: Google Speech API key (optional for basic usage)
        """
        super().__init__(language)
        self.recognizer = None
        self.microphone = None
        self.api_key = api_key
        self.listening_thread = None
        
        if ONLINE_AVAILABLE:
            self._initialize_recognizer()
    
    def _initialize_recognizer(self) -> bool:
        """Initialize the speech recognition components."""
        try:
            if not ONLINE_AVAILABLE or sr is None:
                return False
            self.recognizer = sr.Recognizer()
            self.microphone = sr.Microphone()
            
            # Adjust for ambient noise
            with self.microphone as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
            
            logger.info("Initialized online speech recognizer")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize online recognizer: {e}")
            return False
    
    def is_available(self) -> bool:
        """Check if online recognition is available."""
        return ONLINE_AVAILABLE and self.recognizer is not None and sr is not None
    
    def get_supported_languages(self) -> List[str]:
        """Get supported languages."""
        return [
            "pt-BR", "en-US", "en-GB", "es-ES", "es-MX", "fr-FR", "fr-CA",
            "de-DE", "it-IT", "ru-RU", "ja-JP", "ko-KR", "zh-CN", "zh-TW",
            "ar-SA", "hi-IN", "th-TH", "vi-VN", "nl-NL", "sv-SE", "no-NO",
            "da-DK", "fi-FI", "pl-PL", "tr-TR", "cs-CZ", "hu-HU", "ro-RO",
            "bg-BG", "hr-HR", "sk-SK", "sl-SI", "et-EE", "lv-LV", "lt-LT"
        ]
    
    def start_listening(self, callback: Callable[[str], None]) -> bool:
        """Start listening for speech."""
        if not self.is_available():
            logger.error("Online recognizer not available")
            return False
        
        if self.is_listening:
            logger.warning("Already listening")
            return True
        
        try:
            self.callback = callback
            self.is_listening = True
            
            # Start listening in a separate thread
            self.listening_thread = threading.Thread(target=self._listening_loop, daemon=True)
            self.listening_thread.start()
            
            logger.info("Started online speech recognition")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start listening: {e}")
            self.is_listening = False
            return False
    
    def stop_listening(self) -> bool:
        """Stop listening for speech."""
        if not self.is_listening:
            return True
        
        try:
            self.is_listening = False
            
            # Wait for listening thread to finish
            if self.listening_thread and self.listening_thread.is_alive():
                self.listening_thread.join(timeout=2.0)
            
            logger.info("Stopped online speech recognition")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop listening: {e}")
            return False
    
    def _listening_loop(self):
        """Main listening loop running in separate thread."""
        while self.is_listening:
            try:
                with self.microphone as source:
                    # Listen for audio with timeout
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                
                if not self.is_listening:
                    break
                
                # Recognize speech
                try:
                    text = self.recognizer.recognize_google(
                        audio, 
                        language=self.language,
                        key=self.api_key
                    )
                    
                    if text and text.strip() and self.callback:
                        logger.debug(f"Recognized: {text}")
                        self.callback(text.strip())
                
                except sr.UnknownValueError:
                    # Speech was unintelligible
                    logger.debug("Could not understand audio")
                except sr.RequestError as e:
                    logger.error(f"Speech recognition service error: {e}")
                except Exception as e:
                    logger.error(f"Recognition error: {e}")
            
            except sr.WaitTimeoutError:
                # Timeout waiting for speech, continue listening
                continue
            except Exception as e:
                if self.is_listening:
                    logger.error(f"Listening error: {e}")
                break
    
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
        
        try:
            with self.microphone as source:
                logger.debug("Listening for speech...")
                audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            
            text = self.recognizer.recognize_google(
                audio, 
                language=self.language,
                key=self.api_key
            )
            
            return text.strip() if text else None
            
        except sr.UnknownValueError:
            logger.debug("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Speech recognition service error: {e}")
            return None
        except Exception as e:
            logger.error(f"Recognition error: {e}")
            return None
