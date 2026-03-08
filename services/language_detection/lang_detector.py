import logging
from typing import Optional

logger = logging.getLogger(__name__)

class LanguageDetector:
    def __init__(self):
        """Initialize language detection service"""
        self.supported_languages = ['en', 'hi', 'ta']
        
    async def detect_language(self, text: str) -> str:
        """
        Detect language of input text
        
        Args:
            text: Input text
            
        Returns:
            Language code (en, hi, ta)
        """
        try:
            # Simple keyword-based detection for demo
            text_lower = text.lower()
            
            # Check for Hindi keywords
            hindi_keywords = ['मुझे', 'करना', 'है', 'से', 'के', 'मैं', 'आप', 'डॉक्टर', 'अपॉइंटमेंट']
            if any(keyword in text_lower for keyword in hindi_keywords):
                return 'hi'
            
            # Check for Tamil keywords  
            tamil_keywords = ['நான்', 'செய்', 'இருக்கிறது', 'மருத்துவர்', 'நேரம்', 'அனுப்பம்']
            if any(keyword in text_lower for keyword in tamil_keywords):
                return 'ta'
            
            # Default to English
            return 'en'
            
        except Exception as e:
            logger.error(f"Language detection failed: {str(e)}")
            return 'en'  # Default to English
    
    def is_healthy(self) -> bool:
        """Check if the service is healthy"""
        return True
