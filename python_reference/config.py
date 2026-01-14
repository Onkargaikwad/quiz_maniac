"""
Configuration Module for QuizGenius AI Pipeline

This module handles environment configuration and API setup.
It loads the Google Gemini API key from environment variables.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the QuizGenius AI application"""
    
    # Google Gemini API Configuration
    GEMINI_API_KEY = os.getenv('API_KEY', '')
    
    # Model Configuration (as per README.md)
    TOPIC_EXTRACTION_MODEL = 'gemini-3-flash-preview'  # Fast, efficient for structural analysis
    QUIZ_GENERATION_MODEL = 'gemini-3-pro-preview'     # Deeper reasoning for quality questions
    
    # Context Window Settings
    MAX_CONTEXT_TOKENS = 1_000_000  # Gemini's native long context window
    
    # Default Quiz Settings
    DEFAULT_QUESTION_COUNT = 5
    
    @classmethod
    def validate(cls):
        """Validate that required configuration is present"""
        if not cls.GEMINI_API_KEY:
            raise ValueError("API_KEY not found in environment variables. Please set it in .env file")
        return True

# Validate configuration on import
Config.validate()
