"""
Voice Commander - Main Application
Cross-platform voice command application with web interface and system tray.
"""

import logging
import signal
import sys
import threading
import time
from pathlib import Path

from config_manager import ConfigManager
from command_processor import CommandProcessor
from speech_recognition.speech_manager import SpeechManager
from listening_manager import ListeningManager
from system_tray import SystemTrayManager
from web_interface.server import WebServer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('voice_commander.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class VoiceCommanderApp:
    """Main Voice Commander application class."""
    
    def __init__(self):
        """Initialize the Voice Commander application."""
        self.config_manager = None
        self.command_processor = None
        self.speech_manager = None
        self.listening_manager = None
        self.system_tray = None
        self.web_server = None
        
        self.is_running = False
        self.shutdown_event = threading.Event()
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def initialize(self) -> bool:
        """
        Initialize all application components.
        
        Returns:
            True if initialized successfully, False otherwise
        """
        try:
            logger.info("Initializing Voice Commander...")
            
            # Initialize configuration manager
            self.config_manager = ConfigManager()
            logger.info("Configuration manager initialized")
            
            # Initialize command processor
            self.command_processor = CommandProcessor(self.config_manager)
            logger.info("Command processor initialized")
            
            # Initialize speech manager
            self.speech_manager = SpeechManager(
                language=self.config_manager.get_language(),
                mode=self.config_manager.get_recognition_mode()
            )
            logger.info("Speech manager initialized")
            
            # Initialize listening manager
            self.listening_manager = ListeningManager(
                self.config_manager,
                self.speech_manager
            )
            self.listening_manager.set_speech_callback(self._on_speech_recognized)
            logger.info("Listening manager initialized")
            
            # Initialize system tray
            self.system_tray = SystemTrayManager(
                self.config_manager,
                web_port=5000
            )
            self.system_tray.set_callbacks(
                on_toggle_listening=self._toggle_listening,
                on_open_interface=self._open_web_interface,
                on_exit=self._shutdown
            )
            logger.info("System tray initialized")
            
            # Initialize web server
            self.web_server = WebServer(
                self.config_manager,
                self.command_processor,
                port=5000
            )
            logger.info("Web server initialized")
            
            logger.info("Voice Commander initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize Voice Commander: {e}")
            return False
    
    def start(self) -> bool:
        """
        Start the Voice Commander application.
        
        Returns:
            True if started successfully, False otherwise
        """
        if self.is_running:
            logger.warning("Voice Commander already running")
            return True
        
        try:
            logger.info("Starting Voice Commander...")
            
            # Start system tray
            if self.system_tray.is_available():
                if not self.system_tray.start():
                    logger.error("Failed to start system tray")
                    return False
                logger.info("System tray started")
            else:
                logger.warning("System tray not available")
            
            # Start web server
            if not self.web_server.start(open_browser=False):
                logger.error("Failed to start web server")
                return False
            logger.info(f"Web server started at {self.web_server.get_url()}")
            
            # Start listening if configured
            listening_mode = self.config_manager.get_listening_mode()
            if listening_mode == "always_on":
                if not self.listening_manager.start_listening():
                    logger.warning("Failed to start listening")
                else:
                    logger.info("Started listening (always-on mode)")
            else:
                logger.info(f"Push-to-talk mode enabled (hotkey: {self.config_manager.get_hotkey()})")
            
            self.is_running = True
            logger.info("Voice Commander started successfully")
            
            # Update system tray status
            self._update_tray_status()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start Voice Commander: {e}")
            return False
    
    def run(self):
        """Run the main application loop."""
        try:
            while self.is_running and not self.shutdown_event.is_set():
                # Check if components are still running
                if self.system_tray and not self.system_tray.is_running:
                    logger.warning("System tray stopped unexpectedly")
                    break
                
                # Sleep for a short time to prevent busy waiting
                self.shutdown_event.wait(1.0)
                
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Shutdown the application gracefully."""
        if not self.is_running:
            return
        
        logger.info("Shutting down Voice Commander...")
        
        try:
            # Stop listening
            if self.listening_manager:
                self.listening_manager.stop_listening()
                logger.info("Stopped listening")
            
            # Stop web server
            if self.web_server:
                self.web_server.stop()
                logger.info("Stopped web server")
            
            # Stop system tray
            if self.system_tray:
                self.system_tray.stop()
                logger.info("Stopped system tray")
            
            self.is_running = False
            self.shutdown_event.set()
            
            logger.info("Voice Commander shutdown complete")
            
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
    
    def _signal_handler(self, signum, frame):
        """Handle system signals for graceful shutdown."""
        logger.info(f"Received signal {signum}")
        self.shutdown()
        sys.exit(0)
    
    def _on_speech_recognized(self, text: str):
        """
        Handle recognized speech.
        
        Args:
            text: Recognized speech text
        """
        try:
            logger.info(f"Speech recognized: '{text}'")
            
            # Process the command
            success = self.command_processor.process_command(text)
            
            if success:
                # Show notification
                if self.system_tray:
                    self.system_tray.show_notification(
                        "Comando Executado",
                        f"'{text}' executado com sucesso"
                    )
            else:
                logger.debug(f"No matching command found for: '{text}'")
                
        except Exception as e:
            logger.error(f"Error processing speech: {e}")
    
    def _toggle_listening(self):
        """Toggle listening state."""
        try:
            if self.listening_manager.is_listening_active():
                if self.listening_manager.pause_listening():
                    self.system_tray.update_status("paused")
                    logger.info("Paused listening")
                else:
                    logger.error("Failed to pause listening")
            else:
                if self.listening_manager.resume_listening():
                    self.system_tray.update_status("listening")
                    logger.info("Resumed listening")
                else:
                    logger.error("Failed to resume listening")
            
            self._update_tray_status()
            
        except Exception as e:
            logger.error(f"Error toggling listening: {e}")
    
    def _open_web_interface(self):
        """Open web interface in browser."""
        try:
            import webbrowser
            webbrowser.open(self.web_server.get_url())
        except Exception as e:
            logger.error(f"Failed to open web interface: {e}")
    
    def _shutdown(self):
        """Shutdown the application."""
        self.shutdown()
    
    def _update_tray_status(self):
        """Update system tray status."""
        try:
            if not self.system_tray:
                return
            
            if self.listening_manager.is_listening_active():
                mode = self.listening_manager.get_current_mode()
                if mode == "push_to_talk":
                    self.system_tray.update_status("push_to_talk")
                else:
                    self.system_tray.update_status("listening")
            else:
                self.system_tray.update_status("stopped")
            
            # Update recognition mode
            recognition_mode = self.config_manager.get_recognition_mode()
            self.system_tray.update_recognition_mode(recognition_mode)
            
        except Exception as e:
            logger.error(f"Error updating tray status: {e}")
    
    def reload_config(self):
        """Reload configuration from file."""
        try:
            self.config_manager.load_config()
            self.command_processor.reload_commands()
            self.listening_manager.reload_config()
            
            # Update speech manager settings
            self.speech_manager.set_language(self.config_manager.get_language())
            self.speech_manager.set_mode(self.config_manager.get_recognition_mode())
            
            logger.info("Configuration reloaded")
            
        except Exception as e:
            logger.error(f"Error reloading configuration: {e}")


def main():
    """Main entry point."""
    try:
        # Create and initialize application
        app = VoiceCommanderApp()
        
        if not app.initialize():
            logger.error("Failed to initialize Voice Commander")
            sys.exit(1)
        
        # Start application
        if not app.start():
            logger.error("Failed to start Voice Commander")
            sys.exit(1)
        
        # Run main loop
        app.run()
        
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
