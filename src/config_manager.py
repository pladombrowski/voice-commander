"""
Configuration Manager for Voice Commander
Handles loading, saving, and managing application configuration.
"""

import json
import os
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class ConfigManager:
    """Manages application configuration with JSON file persistence."""
    
    def __init__(self, config_path: str = "config.json"):
        """
        Initialize the configuration manager.
        
        Args:
            config_path: Path to the configuration JSON file
        """
        self.config_path = Path(config_path)
        self.config = self._load_default_config()
        self.load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration values."""
        return {
            "language": "pt-BR",
            "recognition_mode": "offline",
            "listening_mode": "always_on",
            "hotkey": "ctrl+shift+space",
            "similarity_threshold": 0.8,
            "audio_device": None,
            "commands": [
                {
                    "phrase": "copiar o texto",
                    "actions": [
                        {"type": "keyboard", "keys": ["ctrl", "c"]}
                    ]
                },
                {
                    "phrase": "colar o texto",
                    "actions": [
                        {"type": "keyboard", "keys": ["ctrl", "v"]}
                    ]
                },
                {
                    "phrase": "abrir terminal",
                    "actions": [
                        {"type": "application", "path": "gnome-terminal"}
                    ]
                }
            ]
        }
    
    def load_config(self) -> bool:
        """
        Load configuration from file.
        
        Returns:
            True if loaded successfully, False otherwise
        """
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # Merge with defaults to ensure all keys exist
                    self.config.update(loaded_config)
                logger.info(f"Configuration loaded from {self.config_path}")
                return True
            else:
                logger.info("Configuration file not found, using defaults")
                self.save_config()  # Create default config file
                return True
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            return False
    
    def save_config(self) -> bool:
        """
        Save configuration to file.
        
        Returns:
            True if saved successfully, False otherwise
        """
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            logger.info(f"Configuration saved to {self.config_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value.
        
        Args:
            key: Configuration key (supports dot notation for nested keys)
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self.config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value.
        
        Args:
            key: Configuration key (supports dot notation for nested keys)
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        # Navigate to the parent of the target key
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        # Set the value
        config[keys[-1]] = value
        logger.debug(f"Set config {key} = {value}")
    
    def get_commands(self) -> List[Dict[str, Any]]:
        """Get all voice commands."""
        return self.config.get("commands", [])
    
    def add_command(self, phrase: str, actions: List[Dict[str, Any]]) -> bool:
        """
        Add a new voice command.
        
        Args:
            phrase: Voice command phrase
            actions: List of actions to execute
            
        Returns:
            True if added successfully, False otherwise
        """
        try:
            command = {
                "phrase": phrase,
                "actions": actions
            }
            self.config["commands"].append(command)
            self.save_config()
            logger.info(f"Added command: {phrase}")
            return True
        except Exception as e:
            logger.error(f"Failed to add command: {e}")
            return False
    
    def update_command(self, index: int, phrase: str, actions: List[Dict[str, Any]]) -> bool:
        """
        Update an existing voice command.
        
        Args:
            index: Index of the command to update
            phrase: New voice command phrase
            actions: New list of actions
            
        Returns:
            True if updated successfully, False otherwise
        """
        try:
            if 0 <= index < len(self.config["commands"]):
                self.config["commands"][index] = {
                    "phrase": phrase,
                    "actions": actions
                }
                self.save_config()
                logger.info(f"Updated command at index {index}: {phrase}")
                return True
            else:
                logger.error(f"Invalid command index: {index}")
                return False
        except Exception as e:
            logger.error(f"Failed to update command: {e}")
            return False
    
    def remove_command(self, index: int) -> bool:
        """
        Remove a voice command.
        
        Args:
            index: Index of the command to remove
            
        Returns:
            True if removed successfully, False otherwise
        """
        try:
            if 0 <= index < len(self.config["commands"]):
                removed_command = self.config["commands"].pop(index)
                self.save_config()
                logger.info(f"Removed command: {removed_command['phrase']}")
                return True
            else:
                logger.error(f"Invalid command index: {index}")
                return False
        except Exception as e:
            logger.error(f"Failed to remove command: {e}")
            return False
    
    def get_language(self) -> str:
        """Get the configured language."""
        return self.config.get("language", "pt-BR")
    
    def set_language(self, language: str) -> None:
        """Set the language for speech recognition."""
        self.set("language", language)
        self.save_config()
    
    def get_recognition_mode(self) -> str:
        """Get the speech recognition mode (offline/online)."""
        return self.config.get("recognition_mode", "offline")
    
    def set_recognition_mode(self, mode: str) -> None:
        """Set the speech recognition mode."""
        if mode in ["offline", "online"]:
            self.set("recognition_mode", mode)
            self.save_config()
        else:
            logger.error(f"Invalid recognition mode: {mode}")
    
    def get_listening_mode(self) -> str:
        """Get the listening mode (always_on/push_to_talk)."""
        return self.config.get("listening_mode", "always_on")
    
    def set_listening_mode(self, mode: str) -> None:
        """Set the listening mode."""
        if mode in ["always_on", "push_to_talk"]:
            self.set("listening_mode", mode)
            self.save_config()
        else:
            logger.error(f"Invalid listening mode: {mode}")
    
    def get_hotkey(self) -> str:
        """Get the push-to-talk hotkey."""
        return self.config.get("hotkey", "ctrl+shift+space")
    
    def set_hotkey(self, hotkey: str) -> None:
        """Set the push-to-talk hotkey."""
        self.set("hotkey", hotkey)
        self.save_config()
    
    def get_similarity_threshold(self) -> float:
        """Get the similarity threshold for command matching."""
        return self.config.get("similarity_threshold", 0.8)
    
    def set_similarity_threshold(self, threshold: float) -> None:
        """Set the similarity threshold for command matching."""
        if 0.0 <= threshold <= 1.0:
            self.set("similarity_threshold", threshold)
            self.save_config()
        else:
            logger.error(f"Invalid similarity threshold: {threshold}")
    
    def get_audio_device(self) -> Optional[str]:
        """Get the configured audio device."""
        return self.config.get("audio_device")
    
    def set_audio_device(self, device: Optional[str]) -> None:
        """Set the audio device for recording."""
        self.set("audio_device", device)
        self.save_config()
    
    def to_dict(self) -> Dict[str, Any]:
        """Get the complete configuration as a dictionary."""
        return self.config.copy()


