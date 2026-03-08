# Voice AI Agent - Real-Time Multilingual Clinical Appointment Booking System

## Overview

This is a **Real-Time Voice AI Agent** that communicates with patients and manages clinical appointments automatically through voice conversations. The system supports **English, Hindi, and Tamil** languages and maintains contextual memory for personalized interactions.

## Features

### Core Functionality
- ✅ **Voice-to-Text** conversion using Whisper
- ✅ **Text-to-Speech** responses using gTTS
- ✅ **Multilingual Support** (English, Hindi, Tamil)
- ✅ **AI Agent Reasoning** with OpenAI GPT
- ✅ **Appointment Management** (Book, Cancel, Reschedule)
- ✅ **Real-time Communication** via WebSockets
- ✅ **Contextual Memory** (Session + Persistent)
- ✅ **Performance Optimization** (< 450ms latency)

### AI Components
- **Speech-to-Text**: Whisper model for accurate transcription
- **Language Detection**: Automatic language identification
- **LLM Agent**: GPT-3.5-turbo for intent understanding
- **Tool Orchestration**: Appointment booking tools
- **Text-to-Speech**: gTTS for natural voice responses

## Architecture

```
User Speech
     ↓
Speech-to-Text (Whisper)
     ↓
Language Detection
     ↓
AI Agent (LLM)
     ↓
Tool Orchestration
     ↓
Appointment Service
     ↓
Text Response
     ↓
Text-to-Speech (gTTS)
     ↓
Audio Response
```

## Project Structure

```
voice-ai-agent/
├── backend/
│   ├── main.py                 # FastAPI server
│   ├── api/                    # API endpoints
│   ├── controllers/            # Request handlers
│   └── routes/                 # Route definitions
├── agent/
│   ├── reasoning/
│   │   └── llm_agent.py        # AI reasoning engine
│   └── tools/
│       └── appointment_tools.py # Appointment management
├── services/
│   ├── speech_to_text/
│   │   └── whisper_service.py   # STT service
│   ├── text_to_speech/
│   │   └── tts_service.py       # TTS service
│   └── language_detection/
│       └── lang_detector.py     # Language detection
├── memory/
│   ├── session_memory/
│   │   └── redis_session.py     # Session storage
│   └── persistent_memory/
│       └── db_memory.py         # Long-term storage
├── scheduler/
│   └── appointment_engine/
│       └── booking_engine.py    # Scheduling logic
├── frontend/
│   └── demo.html               # Web interface
├── docs/                       # Documentation
└── requirements.txt           # Dependencies
```

## Installation

### Prerequisites
- Python 3.8+
- Redis (optional, falls back to in-memory)
- SQLite (included)

### Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd voice-ai-agent
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment variables** (optional)
```bash
# Create .env file
echo "OPENAI_API_KEY=your_openai_api_key" > .env
```

4. **Run the server**
```bash
python backend/main.py
```

5. **Access the demo**
Open your browser and navigate to `http://localhost:8000`

## Usage

### Voice Interaction
1. Click "Start Recording"
2. Speak clearly in English, Hindi, or Tamil
3. Click "Stop Recording"
4. View transcription and AI response
5. Listen to audio response

### Text Input (Testing)
1. Click "Test Text Input"
2. Type your request
3. Click OK
4. Receive AI response

### Supported Commands
- **Book appointment**: "Book appointment for tomorrow"
- **Cancel appointment**: "Cancel my appointment"
- **Reschedule**: "Change appointment to Friday"
- **Check availability**: "Check available slots"
- **Get details**: "What are my appointments?"

## Performance

### Latency Breakdown
- **Speech Recognition**: ~100ms
- **Language Detection**: ~10ms
- **LLM Reasoning**: ~150ms
- **Tool Execution**: ~50ms
- **Speech Synthesis**: ~80ms
- **Total**: < 450ms target

### Optimization Features
- Tiny Whisper model for fast transcription
- In-memory fallback for Redis
- Efficient WebSocket communication
- Parallel processing where possible

## Configuration

### Environment Variables
```bash
OPENAI_API_KEY=your_openai_api_key
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
```

### Whisper Model
Default: `tiny` (fastest)
Options: `tiny`, `base`, `small`, `medium`, `large`

### Language Support
- **English**: Full support
- **Hindi**: Full support
- **Tamil**: Full support

## API Endpoints

### WebSocket
- `ws://localhost:8000/ws/{session_id}` - Real-time communication

### HTTP
- `GET /` - Demo interface
- `GET /health` - Service health check

## Memory System

### Session Memory
- Stores current conversation context
- Tracks pending intents
- Maintains language preferences
- TTL: 1 hour

### Persistent Memory
- Long-term patient history
- Appointment records
- User preferences
- Conversation logs

## Error Handling

### Graceful Degradation
- Redis failure → In-memory fallback
- OpenAI failure → Demo mode responses
- Whisper failure → Error message
- TTS failure → Text response only

### Common Errors
- **Microphone access**: Browser permission required
- **Network issues**: WebSocket reconnection
- **Audio format**: Automatic format conversion

## Testing

### Test Scenarios
1. **Book appointment**: Verify appointment creation
2. **Cancel appointment**: Verify cancellation
3. **Reschedule**: Verify time change
4. **Language switching**: Verify multilingual support
5. **Conflict detection**: Verify double booking prevention

### Performance Testing
- Latency measurement in logs
- WebSocket connection stability
- Memory usage monitoring
- Error rate tracking

## Deployment

### Docker (Optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["python", "backend/main.py"]
```

### Production Considerations
- Use Redis for session storage
- Configure proper SSL certificates
- Set up monitoring and logging
- Scale horizontally with load balancer

## Known Limitations

### Current Limitations
- Demo mode without OpenAI API key
- In-memory Redis fallback (not persistent)
- Single server deployment
- Limited doctor scheduling logic

### Trade-offs
- **Speed vs Accuracy**: Tiny Whisper model prioritizes speed
- **Complexity vs Reliability**: Simple architecture for stability
- **Features vs Performance**: Optimized for <450ms latency

## Contributing

### Development Setup
1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

### Code Style
- Follow PEP 8
- Use type hints
- Add logging statements
- Write unit tests

## License

This project is for educational and demonstration purposes.

## Support

For issues and questions:
1. Check the logs for error messages
2. Verify all dependencies are installed
3. Test with text input first
4. Check microphone permissions

---

**Note**: This system demonstrates real-time voice AI capabilities for healthcare appointment booking. In production, additional security, compliance, and scalability features would be required.
