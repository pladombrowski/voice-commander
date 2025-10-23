"""
Flask Web Server for Voice Commander
Provides REST API and web interface for configuration management.
"""

import logging
from flask import Flask, render_template, request, jsonify, send_from_directory
from typing import Optional, Dict, Any, List
import threading
import webbrowser
import time

from config_manager import ConfigManager
from command_processor import CommandProcessor

logger = logging.getLogger(__name__)


class WebServer:
    """Flask web server for Voice Commander interface."""
    
    def __init__(self, config_manager: ConfigManager, command_processor: CommandProcessor, 
                 port: int = 5001, host: str = "127.0.0.1"):
        """
        Initialize web server.
        
        Args:
            config_manager: Configuration manager instance
            command_processor: Command processor instance
            port: Port to run the server on
            host: Host to bind the server to
        """
        self.config_manager = config_manager
        self.command_processor = command_processor
        self.port = port
        self.host = host
        self.app = None
        self.server_thread = None
        self.is_running = False
        
        self._create_app()
    
    def _create_app(self):
        """Create Flask application with routes."""
        self.app = Flask(__name__, 
                        template_folder='templates',
                        static_folder='static')
        
        # Configure logging
        self.app.logger.setLevel(logging.INFO)
        
        # Routes
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup Flask routes."""
        
        @self.app.route('/')
        def index():
            """Main page."""
            return render_template('index.html')
        
        @self.app.route('/api/config', methods=['GET'])
        def get_config():
            """Get current configuration."""
            try:
                config = self.config_manager.to_dict()
                return jsonify({"success": True, "config": config})
            except Exception as e:
                logger.error(f"Failed to get config: {e}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route('/api/config', methods=['POST'])
        def update_config():
            """Update configuration."""
            try:
                data = request.get_json()
                if not data:
                    return jsonify({"success": False, "error": "No data provided"}), 400
                
                # Update configuration
                for key, value in data.items():
                    if key == "commands":
                        # Handle commands separately
                        continue
                    else:
                        self.config_manager.set(key, value)
                
                # Update commands if provided
                if "commands" in data:
                    # Clear existing commands
                    self.config_manager.config["commands"] = []
                    for cmd in data["commands"]:
                        self.config_manager.add_command(cmd["phrase"], cmd["actions"])
                
                self.config_manager.save_config()
                self.command_processor.reload_commands()
                
                return jsonify({"success": True})
            except Exception as e:
                logger.error(f"Failed to update config: {e}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route('/api/commands', methods=['GET'])
        def get_commands():
            """Get all voice commands."""
            try:
                commands = self.command_processor.get_commands()
                return jsonify({"success": True, "commands": commands})
            except Exception as e:
                logger.error(f"Failed to get commands: {e}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route('/api/commands', methods=['POST'])
        def add_command():
            """Add a new voice command."""
            try:
                data = request.get_json()
                if not data or "phrase" not in data or "actions" not in data:
                    return jsonify({"success": False, "error": "Missing phrase or actions"}), 400
                
                success = self.command_processor.add_command(data["phrase"], data["actions"])
                if success:
                    return jsonify({"success": True})
                else:
                    return jsonify({"success": False, "error": "Failed to add command"}), 500
            except Exception as e:
                logger.error(f"Failed to add command: {e}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route('/api/commands/<int:index>', methods=['PUT'])
        def update_command(index):
            """Update a voice command."""
            try:
                data = request.get_json()
                if not data or "phrase" not in data or "actions" not in data:
                    return jsonify({"success": False, "error": "Missing phrase or actions"}), 400
                
                success = self.command_processor.update_command(index, data["phrase"], data["actions"])
                if success:
                    return jsonify({"success": True})
                else:
                    return jsonify({"success": False, "error": "Failed to update command"}), 500
            except Exception as e:
                logger.error(f"Failed to update command: {e}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route('/api/commands/<int:index>', methods=['DELETE'])
        def delete_command(index):
            """Delete a voice command."""
            try:
                success = self.command_processor.remove_command(index)
                if success:
                    return jsonify({"success": True})
                else:
                    return jsonify({"success": False, "error": "Failed to delete command"}), 500
            except Exception as e:
                logger.error(f"Failed to delete command: {e}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route('/api/commands/test', methods=['POST'])
        def test_command():
            """Test a voice command phrase."""
            try:
                data = request.get_json()
                if not data or "phrase" not in data:
                    return jsonify({"success": False, "error": "Missing phrase"}), 400
                
                # Test the phrase
                result = self.command_processor.test_command(data["phrase"])
                return jsonify({"success": True, "matches": result})
            except Exception as e:
                logger.error(f"Failed to test command: {e}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route('/api/commands/search', methods=['POST'])
        def search_commands():
            """Search voice commands."""
            try:
                data = request.get_json()
                if not data or "query" not in data:
                    return jsonify({"success": False, "error": "Missing query"}), 400
                
                results = self.command_processor.search_commands(data["query"])
                return jsonify({"success": True, "results": results})
            except Exception as e:
                logger.error(f"Failed to search commands: {e}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route('/api/actions/types', methods=['GET'])
        def get_action_types():
            """Get supported action types."""
            try:
                from ..actions.action_executor import ActionManager
                action_manager = ActionManager()
                types = action_manager.get_supported_action_types()
                return jsonify({"success": True, "types": types})
            except Exception as e:
                logger.error(f"Failed to get action types: {e}")
                return jsonify({"success": False, "error": str(e)}), 500
        
        @self.app.route('/api/health', methods=['GET'])
        def health_check():
            """Health check endpoint."""
            return jsonify({"success": True, "status": "healthy"})
    
    def start(self, open_browser: bool = True) -> bool:
        """
        Start the web server.
        
        Args:
            open_browser: Whether to open browser automatically
            
        Returns:
            True if started successfully, False otherwise
        """
        if self.is_running:
            logger.warning("Web server already running")
            return True
        
        try:
            # Start server in separate thread
            self.server_thread = threading.Thread(
                target=self._run_server, 
                daemon=True
            )
            self.server_thread.start()
            
            # Wait a moment for server to start
            time.sleep(1)
            
            self.is_running = True
            logger.info(f"Web server started on http://{self.host}:{self.port}")
            
            # Open browser if requested
            if open_browser:
                try:
                    webbrowser.open(f"http://{self.host}:{self.port}")
                except Exception as e:
                    logger.warning(f"Failed to open browser: {e}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start web server: {e}")
            return False
    
    def stop(self) -> bool:
        """
        Stop the web server.
        
        Returns:
            True if stopped successfully, False otherwise
        """
        if not self.is_running:
            return True
        
        try:
            # Note: Flask doesn't have a built-in way to stop the server
            # In a real implementation, you might want to use a different WSGI server
            self.is_running = False
            logger.info("Web server stopped")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop web server: {e}")
            return False
    
    def _run_server(self):
        """Run the Flask server (called in separate thread)."""
        try:
            self.app.run(
                host=self.host,
                port=self.port,
                debug=False,
                use_reloader=False,
                threaded=True
            )
        except Exception as e:
            logger.error(f"Web server error: {e}")
    
    def get_url(self) -> str:
        """Get the server URL."""
        return f"http://{self.host}:{self.port}"
