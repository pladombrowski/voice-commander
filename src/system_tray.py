"""
System Tray Manager for Voice Commander
Provides system tray integration with context menu and status indicators.
"""

import logging
import threading
import webbrowser
from typing import Optional, Callable
from pathlib import Path

try:
    import pystray
    from PIL import Image, ImageDraw
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False

logger = logging.getLogger(__name__)


class SystemTrayManager:
    """Manages system tray icon and context menu."""
    
    def __init__(self, config_manager, web_port: int = 5000):
        """
        Initialize system tray manager.
        
        Args:
            config_manager: Configuration manager instance
            web_port: Port for web interface
        """
        self.config_manager = config_manager
        self.web_port = web_port
        self.tray_icon = None
        self.tray_thread = None
        self.is_running = False
        
        # Callbacks
        self.on_toggle_listening = None
        self.on_open_interface = None
        self.on_exit = None
        
        # Status
        self.listening_status = "stopped"  # stopped, listening, paused, push_to_talk
        self.recognition_mode = "offline"
        
        if TRAY_AVAILABLE:
            self._create_icons()
    
    def _create_icons(self):
        """Create tray icons for different states."""
        # Create base icon (16x16)
        size = 16
        
        # Active icon (listening)
        self.active_icon = self._create_icon(size, (0, 255, 0))  # Green
        
        # Inactive icon (stopped/paused)
        self.inactive_icon = self._create_icon(size, (128, 128, 128))  # Gray
        
        # Push-to-talk icon (blue)
        self.ptt_icon = self._create_icon(size, (0, 0, 255))  # Blue
    
    def _create_icon(self, size: int, color: tuple) -> Image.Image:
        """Create an icon with the specified color."""
        # Create a simple microphone icon
        image = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        
        # Draw microphone shape
        margin = 2
        mic_width = size - 2 * margin
        mic_height = int(mic_width * 1.2)
        
        # Microphone body
        body_x = margin
        body_y = margin
        body_width = mic_width
        body_height = int(mic_height * 0.7)
        
        draw.rectangle([body_x, body_y, body_x + body_width, body_y + body_height], 
                      fill=color, outline=(0, 0, 0))
        
        # Microphone stand
        stand_x = body_x + body_width // 2 - 1
        stand_y = body_y + body_height
        stand_width = 2
        stand_height = int(mic_height * 0.3)
        
        draw.rectangle([stand_x, stand_y, stand_x + stand_width, stand_y + stand_height], 
                      fill=color)
        
        # Microphone base
        base_y = stand_y + stand_height
        base_width = mic_width
        base_height = 2
        
        draw.rectangle([body_x, base_y, body_x + base_width, base_y + base_height], 
                      fill=color)
        
        return image
    
    def is_available(self) -> bool:
        """Check if system tray is available."""
        return TRAY_AVAILABLE
    
    def start(self) -> bool:
        """
        Start the system tray.
        
        Returns:
            True if started successfully, False otherwise
        """
        if not self.is_available():
            logger.error("System tray not available")
            return False
        
        if self.is_running:
            logger.warning("System tray already running")
            return True
        
        try:
            # Create menu
            menu = self._create_menu()
            
            # Create tray icon
            self.tray_icon = pystray.Icon(
                "Voice Commander",
                self.inactive_icon,
                "Voice Commander - Stopped",
                menu
            )
            
            # Start tray in separate thread
            self.tray_thread = threading.Thread(target=self._run_tray, daemon=True)
            self.tray_thread.start()
            
            self.is_running = True
            logger.info("System tray started")
            return True
            
        except Exception as e:
            logger.error(f"Failed to start system tray: {e}")
            return False
    
    def stop(self) -> bool:
        """
        Stop the system tray.
        
        Returns:
            True if stopped successfully, False otherwise
        """
        if not self.is_running:
            return True
        
        try:
            if self.tray_icon:
                self.tray_icon.stop()
            
            self.is_running = False
            logger.info("System tray stopped")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop system tray: {e}")
            return False
    
    def _run_tray(self):
        """Run the tray icon (called in separate thread)."""
        try:
            self.tray_icon.run()
        except Exception as e:
            logger.error(f"Tray icon error: {e}")
    
    def _create_menu(self) -> pystray.Menu:
        """Create the context menu."""
        return pystray.Menu(
            pystray.MenuItem(
                "Status: Stopped",
                None,
                enabled=False
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "Start Listening",
                self._on_toggle_listening,
                default=True
            ),
            pystray.MenuItem(
                "Open Web Interface",
                self._on_open_interface
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "Settings",
                pystray.Menu(
                    pystray.MenuItem(
                        f"Language: {self.config_manager.get_language()}",
                        None,
                        enabled=False
                    ),
                    pystray.MenuItem(
                        f"Mode: {self.config_manager.get_recognition_mode()}",
                        None,
                        enabled=False
                    ),
                    pystray.MenuItem(
                        f"Listening: {self.config_manager.get_listening_mode()}",
                        None,
                        enabled=False
                    )
                )
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "Exit",
                self._on_exit
            )
        )
    
    def _on_toggle_listening(self, icon, item):
        """Handle toggle listening menu item."""
        if self.on_toggle_listening:
            self.on_toggle_listening()
    
    def _on_open_interface(self, icon, item):
        """Handle open interface menu item."""
        if self.on_open_interface:
            self.on_open_interface()
        else:
            # Default: open web interface
            webbrowser.open(f"http://localhost:{self.web_port}")
    
    def _on_exit(self, icon, item):
        """Handle exit menu item."""
        if self.on_exit:
            self.on_exit()
        else:
            self.stop()
    
    def update_status(self, status: str):
        """
        Update the listening status.
        
        Args:
            status: New status (stopped, listening, paused, push_to_talk)
        """
        self.listening_status = status
        
        if not self.tray_icon:
            return
        
        try:
            # Update icon based on status
            if status == "listening":
                self.tray_icon.icon = self.active_icon
                self.tray_icon.title = "Voice Commander - Listening"
            elif status == "push_to_talk":
                self.tray_icon.icon = self.ptt_icon
                self.tray_icon.title = "Voice Commander - Push-to-Talk"
            else:  # stopped, paused
                self.tray_icon.icon = self.inactive_icon
                self.tray_icon.title = f"Voice Commander - {status.title()}"
            
            # Update menu
            self.tray_icon.menu = self._create_menu()
            
        except Exception as e:
            logger.error(f"Failed to update tray status: {e}")
    
    def update_recognition_mode(self, mode: str):
        """
        Update the recognition mode.
        
        Args:
            mode: Recognition mode (offline, online)
        """
        self.recognition_mode = mode
        
        if self.tray_icon:
            try:
                self.tray_icon.menu = self._create_menu()
            except Exception as e:
                logger.error(f"Failed to update recognition mode: {e}")
    
    def set_callbacks(self, on_toggle_listening: Optional[Callable] = None,
                     on_open_interface: Optional[Callable] = None,
                     on_exit: Optional[Callable] = None):
        """
        Set callback functions.
        
        Args:
            on_toggle_listening: Callback for toggle listening
            on_open_interface: Callback for open interface
            on_exit: Callback for exit
        """
        self.on_toggle_listening = on_toggle_listening
        self.on_open_interface = on_open_interface
        self.on_exit = on_exit
    
    def show_notification(self, title: str, message: str):
        """
        Show a system notification.
        
        Args:
            title: Notification title
            message: Notification message
        """
        if self.tray_icon:
            try:
                self.tray_icon.notify(message, title)
            except Exception as e:
                logger.error(f"Failed to show notification: {e}")


