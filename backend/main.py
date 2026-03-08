from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import asyncio
import json
import time
import logging
import sys
from typing import Dict, Any
import uuid
import os

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.speech_to_text.whisper_service import WhisperService
from services.language_detection.lang_detector import LanguageDetector
from services.text_to_speech.tts_service import TTSService
from agent.reasoning.llm_agent import LLMAgent
from agent.tools.appointment_tools import AppointmentTools
from memory.session_memory.redis_session import RedisSessionMemory
from memory.persistent_memory.db_memory import PersistentMemory
from scheduler.appointment_engine.booking_engine import BookingEngine

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Voice AI Agent", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Active WebSocket connections
active_connections: Dict[str, WebSocket] = {}

# Latency Tracker
class LatencyTracker:
    def __init__(self):
        self.start_time = None
        self.stt_time = None
        self.lang_detection_time = None
        self.llm_time = None
        self.tool_time = None
        self.tts_time = None
        self.total_time = None
    
    def start(self):
        self.start_time = time.time()
    
    def mark_stt(self):
        self.stt_time = time.time()
    
    def mark_lang_detection(self):
        self.lang_detection_time = time.time()
    
    def mark_llm(self):
        self.llm_time = time.time()
    
    def mark_tool(self):
        self.tool_time = time.time()
    
    def mark_tts(self):
        self.tts_time = time.time()
        self.total_time = time.time()
    
    def get_metrics(self) -> Dict[str, float]:
        return {
            "stt_latency": self.stt_time - self.start_time if self.stt_time and self.start_time else 0,
            "lang_detection_latency": self.lang_detection_time - self.stt_time if self.lang_detection_time and self.stt_time else 0,
            "llm_latency": self.llm_time - self.lang_detection_time if self.llm_time and self.lang_detection_time else 0,
            "tool_latency": self.tool_time - self.llm_time if self.tool_time and self.llm_time else 0,
            "tts_latency": self.tts_time - self.tool_time if self.tts_time and self.tool_time else 0,
            "total_latency": self.total_time - self.start_time if self.total_time and self.start_time else 0
        }

# Initialize services
whisper_service = WhisperService()
lang_detector = LanguageDetector()
tts_service = TTSService()
llm_agent = LLMAgent()
appointment_tools = AppointmentTools()
session_memory = RedisSessionMemory()
persistent_memory = PersistentMemory()
booking_engine = BookingEngine()

@app.post("/test-audio")
async def test_audio_endpoint(request):
    """Simple audio test endpoint"""
    try:
        # Get audio data
        audio_data = await request.body()
        
        logger.info(f"Received audio: {len(audio_data)} bytes")
        
        # Simple transcription without Whisper for testing
        if len(audio_data) > 1000:
            result = "Audio received - Large file detected"
        else:
            result = "Audio received - Processing successful"
        
        logger.info(f"Test result: {result}")
        
        return {"success": True, "result": result, "size": len(audio_data)}
        
    except Exception as e:
        logger.error(f"Test audio error: {str(e)}")
        return {"success": False, "error": str(e)}

@app.get("/simple-demo")
async def serve_simple_demo():
    """Serve simple demo"""
    simple_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "simple_demo.html")
    if os.path.exists(simple_path):
        with open(simple_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>Simple demo not found</h1>")

@app.get("/")
async def serve_demo():
    """Serve the frontend demo"""
    frontend_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "frontend", "demo.html")
    if os.path.exists(frontend_path):
        with open(frontend_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>Voice AI Agent</h1><p>Frontend demo not found. Please check the frontend folder.</p>")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "running",
        "services": {
            "whisper": whisper_service.is_healthy(),
            "tts": tts_service.is_healthy(),
            "redis": session_memory.is_healthy(),
            "database": persistent_memory.is_healthy()
        }
    }

@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """Main WebSocket endpoint for real-time communication"""
    await websocket.accept()
    active_connections[session_id] = websocket
    logger.info(f"WebSocket connected for session: {session_id}")
    
    try:
        while True:
            # Start latency tracking
            latency = LatencyTracker()
            latency.start()
            
            try:
                # Receive message (FastAPI WebSocket sends different types)
                try:
                    # Try to receive as text first (JSON messages)
                    message = await websocket.receive_text()
                    logger.info(f"Received text message: {message[:100]}...")
                    
                    message_obj = json.loads(message)
                    
                    if message_obj.get('type') == 'text':
                        # Handle text input
                        text = message_obj.get('text', '')
                        language = message_obj.get('language', 'en')
                        logger.info(f"Text input received: '{text}' in {language}")
                    else:
                        await websocket.send_json({"error": "Invalid message format"})
                        continue
                        
                except Exception as e:
                    logger.info(f"Receiving bytes message: {str(e)}")
                    # Handle audio data (bytes)
                    try:
                        data = await websocket.receive_bytes()
                        logger.info(f"Received audio data: {len(data)} bytes")
                        
                        # Speech-to-Text
                        text = await whisper_service.transcribe_audio(data)
                        latency.mark_stt()
                        logger.info(f"Transcribed text: '{text}'")
                        
                        if not text or text.strip() == "":
                            logger.warning("Empty transcription detected")
                            error_response = await tts_service.synthesize_speech(
                                text="I didn't hear anything. Please speak clearly and try again.",
                                language="en"
                            )
                            await websocket.send_bytes(error_response)
                            continue
                        
                        # Language Detection
                        language = await lang_detector.detect_language(text)
                        latency.mark_lang_detection()
                        logger.info(f"Detected language: {language}")
                        
                    except Exception as audio_error:
                        logger.warning(f"No audio data received: {str(audio_error)}")
                        break
                
                # Get or create session context
                context = await session_memory.get_session(session_id)
                if context is None:
                    await session_memory.create_session(session_id)
                    context = await session_memory.get_session(session_id)
                
                # LLM Agent reasoning
                agent_response = await llm_agent.process_request(
                    text=text,
                    language=language,
                    context=context
                )
                latency.mark_llm()
                logger.info(f"Agent response: {agent_response}")
                
                # Tool orchestration if needed
                if agent_response.get("requires_action"):
                    tool_result = await appointment_tools.execute_action(
                        action=agent_response.get("action"),
                        parameters=agent_response.get("parameters", {})
                    )
                    latency.mark_tool()
                    
                    final_response = await llm_agent.format_response_with_tool_result(
                        agent_response=agent_response,
                        tool_result=tool_result,
                        language=language
                    )
                else:
                    final_response = agent_response["response"]
                
                latency.mark_tts()
                
                # Update session memory
                await session_memory.update_session(
                    session_id=session_id,
                    context={
                        "last_intent": agent_response.get("intent"),
                        "last_response": final_response,
                        "language": language
                    }
                )
                
                # Send transcription
                await websocket.send_json({
                    "text": text,
                    "language": language,
                    "intent": agent_response.get("intent")
                })
                
                # Generate and send audio response
                response_audio = await tts_service.synthesize_speech(
                    text=final_response,
                    language=language
                )
                await websocket.send_bytes(response_audio)
                
                # Send latency metrics
                metrics = latency.get_metrics()
                await websocket.send_json({
                    "latency": metrics,
                    "intent": agent_response.get("intent")
                })
                
                # Check latency requirement (< 450ms)
                if metrics["total_latency"] > 0.45:
                    logger.warning(f"High latency detected: {metrics['total_latency']:.3f}s")
                
            except Exception as e:
                logger.error(f"Error processing request: {str(e)}")
                try:
                    error_response = await tts_service.synthesize_speech(
                        text="I'm having trouble processing that request. Could you please repeat?",
                        language="en"
                    )
                    await websocket.send_bytes(error_response)
                except:
                    break
                continue
                
    except WebSocketDisconnect:
        logger.info(f"Client {session_id} disconnected")
        if session_id in active_connections:
            del active_connections[session_id]
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        if session_id in active_connections:
            del active_connections[session_id]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
