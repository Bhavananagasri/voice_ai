import logging
import asyncio
from gtts import gTTS
import io
from typing import Optional

logger = logging.getLogger(__name__)

class TTSService:
    def __init__(self):
        """Initialize Text-to-Speech service"""
        self.supported_languages = {
            'en': 'en',
            'hi': 'hi', 
            'ta': 'ta'
        }
        
    async def synthesize_speech(self, text: str, language: str = "en") -> bytes:
        """
        Convert text to speech
        
        Args:
            text: Text to convert to speech
            language: Language code (en, hi, ta)
            
        Returns:
            Audio bytes
        """
        try:
            # Map language codes
            lang_code = self.supported_languages.get(language, 'en')
            
            # Run TTS in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            
            def synthesize():
                tts = gTTS(text=text, lang=lang_code, slow=False)
                audio_buffer = io.BytesIO()
                tts.write_to_fp(audio_buffer)
                audio_buffer.seek(0)
                return audio_buffer.getvalue()
            
            audio_bytes = await loop.run_in_executor(None, synthesize)
            
            logger.info(f"TTS synthesis successful for language: {language}")
            return audio_bytes
            
        except Exception as e:
            logger.error(f"TTS synthesis failed: {str(e)}")
            # Return empty audio bytes on failure
            return b""
    
    def is_healthy(self) -> bool:
        """Check if the service is healthy"""
        return True
