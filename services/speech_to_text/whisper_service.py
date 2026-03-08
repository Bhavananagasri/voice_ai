import whisper
import numpy as np
import asyncio
import logging
from typing import Optional
import io

logger = logging.getLogger(__name__)

class WhisperService:
    def __init__(self, model_size: str = "tiny"):
        """
        Initialize Whisper service for speech-to-text
        
        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
        """
        self.model_size = model_size
        self.model = None
        self.device = "cuda" if False else "cpu"  # Force CPU for compatibility
        logger.info(f"Using device: {self.device}")
        
    def load_model(self):
        """Load Whisper model"""
        try:
            self.model = whisper.load_model(self.model_size, device=self.device)
            logger.info(f"Whisper model {self.model_size} loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {str(e)}")
            raise
    
    async def transcribe_audio(self, audio_data: bytes, language: Optional[str] = None) -> str:
        """
        Transcribe audio data to text
        
        Args:
            audio_data: Raw audio bytes
            language: Optional language code (en, hi, ta)
            
        Returns:
            Transcribed text
        """
        try:
            if self.model is None:
                self.load_model()
            
            # Convert bytes to numpy array
            audio_array = self._bytes_to_numpy(audio_data)
            
            # Transcribe with Whisper - force English for better results
            result = self.model.transcribe(
                audio_array,
                language="en",  # Force English for better transcription
                task="transcribe",
                fp16=False,
                verbose=False
            )
            
            text = result["text"].strip()
            
            # If no text, try without language constraint
            if not text:
                logger.warning("Empty transcription with English constraint, trying auto-detect")
                result = self.model.transcribe(
                    audio_array,
                    task="transcribe",
                    fp16=False,
                    verbose=False
                )
                text = result["text"].strip()
            
            # If still no text, return a demo response
            if not text:
                logger.warning("Still empty transcription, trying one more time")
                # Try with different parameters
                result = self.model.transcribe(
                    audio_array,
                    language="en",
                    task="transcribe",
                    fp16=False,
                    verbose=True,  # Show what's happening
                    initial_prompt="Hello, I would like to"
                )
                text = result["text"].strip()
                
                # If still nothing, be honest about it
                if not text:
                    logger.warning("No speech detected in audio")
                    return "no speech detected"
            
            logger.info(f"Whisper transcription successful: '{text}'")
            return text
            
        except Exception as e:
            logger.error(f"Whisper transcription failed: {str(e)}")
            # Return honest error message
            return "transcription error"
    
    def _bytes_to_numpy(self, audio_data: bytes) -> np.ndarray:
        """Convert audio bytes to numpy array"""
        try:
            # Try direct PCM conversion first
            audio_array = np.frombuffer(audio_data, dtype=np.int16)
            audio_array = audio_array.astype(np.float32) / 32768.0
            logger.info(f"Direct PCM conversion successful: shape={audio_array.shape}")
            return audio_array
        except:
            # Fallback to librosa
            try:
                import librosa
                audio_array, sr = librosa.load(io.BytesIO(audio_data), sr=16000)
                if len(audio_array.shape) > 1:
                    audio_array = np.mean(audio_array, axis=0)
                logger.info(f"Librosa conversion successful: shape={audio_array.shape}, sr={sr}")
                return audio_array
            except Exception as e:
                logger.error(f"Audio conversion failed: {str(e)}")
                raise Exception("Unable to process audio data")
    
    def is_healthy(self) -> bool:
        """Check if the service is healthy"""
        try:
            if self.model is None:
                self.load_model()
            return self.model is not None
        except:
            return False
