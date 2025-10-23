"""
Offline Speech Recognition using Vosk
Provides offline speech recognition capabilities.
"""

import logging
import json
import threading
import queue
import time
from typing import List, Callable, Optional

try:
    import pyaudio
    import vosk
    OFFLINE_AVAILABLE = True
except ImportError:
    OFFLINE_AVAILABLE = False

from .recognizer import SpeechRecognizer

logger = logging.getLogger(__name__)


class OfflineRecognizer(SpeechRecognizer):
    """Offline speech recognition using Vosk."""
    
    def __init__(self, language: str = "pt-BR", model_path: Optional[str] = None):
        """
        Initialize offline recognizer.
        
        Args:
            language: Language code
            model_path: Path to Vosk model (if None, will try to download)
        """
        super().__init__(language)
        self.model = None
        self.recognizer = None
        self.audio_stream = None
        self.audio_queue = queue.Queue()
        self.listening_thread = None
        self.processing_thread = None
        self.model_path = model_path
        self.sample_rate = 16000
        self.chunk_size = 4000
        
        if OFFLINE_AVAILABLE:
            self._load_model()
    
    def _load_model(self) -> bool:
        """Load the Vosk model."""
        try:
            if self.model_path is None:
                # Try to find a model in common locations
                import os
                possible_paths = [
                    "models/vosk-model-small-pt-0.3",
                    "models/vosk-model-small-pt-br-0.3",
                    "models/vosk-model-pt-0.3",
                    "models/vosk-model-pt-br-0.3",
                    "vosk-model-small-pt-0.3",
                    "vosk-model-small-pt-br-0.3",
                    "vosk-model-pt-0.3",
                    "vosk-model-pt-br-0.3"
                ]
                
                for path in possible_paths:
                    if os.path.exists(path):
                        self.model_path = path
                        break
                
                if self.model_path is None:
                    logger.error("No Vosk model found. Please download a model.")
                    return False
            
            if not os.path.exists(self.model_path):
                logger.error(f"Model path does not exist: {self.model_path}")
                return False
            
            self.model = vosk.Model(self.model_path)
            self.recognizer = vosk.KaldiRecognizer(self.model, self.sample_rate)
            logger.info(f"Loaded Vosk model from: {self.model_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load Vosk model: {e}")
            return False
    
    def is_available(self) -> bool:
        """Check if offline recognition is available."""
        return OFFLINE_AVAILABLE and self.model is not None
    
    def get_supported_languages(self) -> List[str]:
        """Get supported languages (depends on available models)."""
        return ["pt-BR", "en-US", "es-ES", "fr-FR", "de-DE"]
    
    def start_listening(self, callback: Callable[[str], None]) -> bool:
        """Start listening for speech."""
        if not self.is_available():
            logger.error("Offline recognizer not available")
            return False
        
        if self.is_listening:
            logger.warning("Already listening")
            return True
        
        try:
            self.callback = callback
            self.is_listening = True
            
            # Start audio capture thread
            self.listening_thread = threading.Thread(target=self._audio_capture_loop, daemon=True)
            self.listening_thread.start()
            
            # Start processing thread
            self.processing_thread = threading.Thread(target=self._processing_loop, daemon=True)
            self.processing_thread.start()
            
            logger.info("Started offline speech recognition")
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
            
            # Stop audio stream
            if self.audio_stream:
                self.audio_stream.stop_stream()
                self.audio_stream.close()
                self.audio_stream = None
            
            # Wait for threads to finish
            if self.listening_thread and self.listening_thread.is_alive():
                self.listening_thread.join(timeout=1.0)
            
            if self.processing_thread and self.processing_thread.is_alive():
                self.processing_thread.join(timeout=1.0)
            
            logger.info("Stopped offline speech recognition")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop listening: {e}")
            return False
    
    def _audio_capture_loop(self):
        """Audio capture loop running in separate thread."""
        try:
            # Initialize audio stream
            audio = pyaudio.PyAudio()
            self.audio_stream = audio.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            logger.debug("Audio stream started")
            
            while self.is_listening:
                try:
                    data = self.audio_stream.read(self.chunk_size, exception_on_overflow=False)
                    self.audio_queue.put(data)
                except Exception as e:
                    if self.is_listening:  # Only log if we're supposed to be listening
                        logger.error(f"Audio capture error: {e}")
                    break
            
        except Exception as e:
            logger.error(f"Audio capture setup failed: {e}")
        finally:
            if hasattr(self, 'audio_stream') and self.audio_stream:
                self.audio_stream.close()
            if 'audio' in locals():
                audio.terminate()
    
    def _processing_loop(self):
        """Audio processing loop running in separate thread."""
        while self.is_listening:
            try:
                # Get audio data from queue
                if not self.audio_queue.empty():
                    data = self.audio_queue.get(timeout=0.1)
                    
                    # Process with Vosk
                    if self.recognizer.AcceptWaveform(data):
                        result = json.loads(self.recognizer.Result())
                        text = result.get('text', '').strip()
                        
                        if text and self.callback:
                            logger.debug(f"Recognized: {text}")
                            self.callback(text)
                    
                    # Check for partial results
                    partial = self.recognizer.PartialResult()
                    if partial:
                        partial_result = json.loads(partial)
                        partial_text = partial_result.get('partial', '').strip()
                        if partial_text:
                            logger.debug(f"Partial: {partial_text}")
                
                else:
                    time.sleep(0.01)  # Small delay to prevent busy waiting
                    
            except queue.Empty:
                continue
            except Exception as e:
                if self.is_listening:
                    logger.error(f"Processing error: {e}")
                break
