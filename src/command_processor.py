"""
Command Processor for Voice Commander
Handles voice command recognition and action execution with fuzzy matching.
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from fuzzywuzzy import fuzz, process

from config_manager import ConfigManager
from actions.action_executor import ActionManager

logger = logging.getLogger(__name__)


class CommandProcessor:
    """Processes voice commands and executes corresponding actions."""
    
    def __init__(self, config_manager: ConfigManager):
        """
        Initialize command processor.
        
        Args:
            config_manager: Configuration manager instance
        """
        self.config_manager = config_manager
        self.action_manager = ActionManager()
        self.commands = []
        self._load_commands()
    
    def _load_commands(self) -> None:
        """Load commands from configuration."""
        self.commands = self.config_manager.get_commands()
        logger.info(f"Loaded {len(self.commands)} voice commands")
    
    def reload_commands(self) -> None:
        """Reload commands from configuration."""
        self._load_commands()
    
    def process_command(self, recognized_text: str) -> bool:
        """
        Process recognized speech and execute matching command.
        
        Args:
            recognized_text: Text recognized from speech
            
        Returns:
            True if a command was matched and executed, False otherwise
        """
        if not recognized_text or not recognized_text.strip():
            return False
        
        # Clean and normalize the text
        cleaned_text = self._clean_text(recognized_text)
        
        # Find best matching command
        best_match = self._find_best_match(cleaned_text)
        
        if best_match:
            command, similarity = best_match
            logger.info(f"Matched command: '{command['phrase']}' (similarity: {similarity:.2f})")
            
            # Execute the command actions
            success = self.action_manager.execute_actions(command['actions'])
            
            if success:
                logger.info(f"Successfully executed command: {command['phrase']}")
            else:
                logger.error(f"Failed to execute command: {command['phrase']}")
            
            return success
        else:
            logger.debug(f"No matching command found for: '{cleaned_text}'")
            return False
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize text for better matching.
        
        Args:
            text: Raw text to clean
            
        Returns:
            Cleaned text
        """
        # Convert to lowercase
        text = text.lower().strip()
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove common filler words (can be customized per language)
        filler_words = ['o', 'a', 'os', 'as', 'um', 'uma', 'de', 'da', 'do', 'das', 'dos', 'em', 'na', 'no', 'nas', 'nos']
        words = text.split()
        words = [word for word in words if word not in filler_words]
        
        return ' '.join(words)
    
    def _find_best_match(self, text: str) -> Optional[Tuple[Dict[str, Any], float]]:
        """
        Find the best matching command using fuzzy matching.
        
        Args:
            text: Cleaned text to match
            
        Returns:
            Tuple of (command, similarity_score) or None if no good match
        """
        if not self.commands:
            return None
        
        # Extract phrases for matching
        phrases = [cmd['phrase'] for cmd in self.commands]
        
        # Use fuzzy matching to find best match
        best_match = process.extractOne(text, phrases, scorer=fuzz.ratio)
        
        if best_match:
            matched_phrase, similarity = best_match
            threshold = self.config_manager.get_similarity_threshold()
            
            if similarity >= (threshold * 100):  # Convert threshold to percentage
                # Find the command object
                for cmd in self.commands:
                    if cmd['phrase'] == matched_phrase:
                        return cmd, similarity / 100.0  # Convert back to 0-1 scale
        
        return None
    
    def add_command(self, phrase: str, actions: List[Dict[str, Any]]) -> bool:
        """
        Add a new voice command.
        
        Args:
            phrase: Voice command phrase
            actions: List of actions to execute
            
        Returns:
            True if added successfully, False otherwise
        """
        success = self.config_manager.add_command(phrase, actions)
        if success:
            self.reload_commands()
        return success
    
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
        success = self.config_manager.update_command(index, phrase, actions)
        if success:
            self.reload_commands()
        return success
    
    def remove_command(self, index: int) -> bool:
        """
        Remove a voice command.
        
        Args:
            index: Index of the command to remove
            
        Returns:
            True if removed successfully, False otherwise
        """
        success = self.config_manager.remove_command(index)
        if success:
            self.reload_commands()
        return success
    
    def get_commands(self) -> List[Dict[str, Any]]:
        """Get all voice commands."""
        return self.commands.copy()
    
    def get_command_by_index(self, index: int) -> Optional[Dict[str, Any]]:
        """
        Get a command by index.
        
        Args:
            index: Command index
            
        Returns:
            Command dictionary or None if index is invalid
        """
        if 0 <= index < len(self.commands):
            return self.commands[index]
        return None
    
    def test_command(self, phrase: str) -> bool:
        """
        Test a command phrase without adding it to configuration.
        
        Args:
            phrase: Phrase to test
            
        Returns:
            True if a matching command would be found, False otherwise
        """
        cleaned_text = self._clean_text(phrase)
        best_match = self._find_best_match(cleaned_text)
        return best_match is not None
    
    def get_similarity_score(self, phrase1: str, phrase2: str) -> float:
        """
        Get similarity score between two phrases.
        
        Args:
            phrase1: First phrase
            phrase2: Second phrase
            
        Returns:
            Similarity score between 0 and 1
        """
        return fuzz.ratio(phrase1, phrase2) / 100.0
    
    def search_commands(self, query: str) -> List[Tuple[Dict[str, Any], float]]:
        """
        Search commands by query with similarity scores.
        
        Args:
            query: Search query
            
        Returns:
            List of (command, similarity_score) tuples sorted by similarity
        """
        if not query or not query.strip():
            return []
        
        cleaned_query = self._clean_text(query)
        results = []
        
        for cmd in self.commands:
            similarity = fuzz.ratio(cleaned_query, cmd['phrase']) / 100.0
            if similarity > 0:
                results.append((cmd, similarity))
        
        # Sort by similarity (descending)
        results.sort(key=lambda x: x[1], reverse=True)
        return results
