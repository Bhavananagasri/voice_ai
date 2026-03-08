import openai
import logging
import json
import asyncio
from typing import Dict, Any, Optional
import os

logger = logging.getLogger(__name__)

class LLMAgent:
    def __init__(self, model: str = "gpt-3.5-turbo"):
        """
        Initialize LLM Agent for appointment booking
        
        Args:
            model: OpenAI model to use
        """
        self.model = model
        self.client = None
        
        # Try to get API key from environment
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key.startswith("sk-"):
            try:
                self.client = openai.OpenAI(api_key=api_key)
                logger.info("OpenAI client initialized")
            except Exception as e:
                logger.warning(f"OpenAI client failed: {e}")
                self.client = None
        else:
            logger.warning("No valid OpenAI API key found, using demo mode")
            self.client = None
        
        # System prompts for different languages
        self.system_prompts = {
            'en': """You are a helpful healthcare appointment booking assistant. Your role is to help patients book, reschedule, or cancel appointments.

Available actions:
1. book_appointment - Book a new appointment
2. cancel_appointment - Cancel an existing appointment  
3. reschedule_appointment - Change appointment time
4. check_availability - Check doctor availability
5. get_appointment_details - Get details of existing appointments

For each user request, return a JSON response with:
- intent: The user's intent (book, cancel, reschedule, check, details)
- action: Specific action to take
- parameters: Dictionary of parameters for the action
- response: Natural language response for the user
- requires_action: Boolean indicating if tool execution is needed

Always return valid JSON format.""",

            'hi': """आप एक सहायक स्वास्थ्य अपॉइंटमेंट बुकिंग सहायक हैं। आपकी भूमिका मरीजों को अपॉइंटमेंट बुक, रीशेड्यूल या रद्द करने में मदद करना है।

उपलब्ध क्रियाएं:
1. book_appointment - नया अपॉइंटमेंट बुक करें
2. cancel_appointment - मौजूदा अपॉइंटमेंट रद्द करें
3. reschedule_appointment - अपॉइंटमेंट समय बदलें
4. check_availability - डॉक्टर उपलब्धता जांचें
5. get_appointment_details - मौजूदा अपॉइंटमेंट का विवरण प्राप्त करें

प्रत्येक उपयोगकर्ता अनुरोध के लिए, JSON प्रतिक्रिया लौटाएं:
- intent: उपयोगकर्ता का इरादा (book, cancel, reschedule, check, details)
- action: लेने के लिए विशिष्ट क्रिया
- parameters: क्रिया के लिए पैरामीटर का शब्दकोश
- response: उपयोगकर्ता के लिए प्राकृतिक भाषा प्रतिक्रिया
- requires_action: बूलियन यह इंगित करता है कि क्या टूल निष्पादन आवश्यक है

हमेशा वैध JSON प्रारूप में उत्तर दें""",

            'ta': """நீங்கள் ஒரு பயனுள்ள சுகாதார அப்பாயிண்ட்மென்ட் முன்பதிவு உதவியாளர். உங்கள் பங்கு நோயாளிகள் அப்பாயிண்ட்மென்ட்களை முன்பதிவு செய்ய, மீண்டும் அட்டவணைப்படுத்த, அல்லது ரத்து செய்ய உதவுவது.

கிடைக்கக்கூடிய செயல்கள்:
1. book_appointment - புதிய அப்பாயிண்ட்மென்ட் முன்பதிவு செய்யவும்
2. cancel_appointment - இருக்கும் அப்பாயிண்ட்மென்ட் ரத்து செய்யவும்
3. reschedule_appointment - அப்பாயிண்ட்மென்ட் நேரத்தை மாற்றவும்
4. check_availability - மருத்துவர் கிடைக்கும் நிலையை சரிபார்க்கவும்
5. get_appointment_details - இருக்கும் அப்பாயிண்ட்மென்ட் விவரங்களைப் பெறவும்

ஒவ்வொரு பயனர் கோரிக்கைக்கும், ஒரு JSON பொருளுடன் பதிலளிக்கவும் அதில் அடங்கும்:
- intent: பயனரின் நோக்கம் (book, cancel, reschedule, check, details)
- action: எடுக்க வேண்டிய குறிப்பிட்ட செயல்
- parameters: செயலுக்கு தேவையான அளவுருக்களின் அகராதி
- response: பயனருக்கு இயல்பான மொழி பதில்
- requires_action: கருவி செயல்படுத்தல் தேவையா என்பதை குறிக்கும் பூலியன்

எப்போதும் செல்லுபடியாகும் JSON வடிவமைப்பில் பதிலளிக்கவும்."""
        }
    
    async def process_request(self, text: str, language: str = "en", context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Process user request and generate agent response
        
        Args:
            text: User input text
            language: Language code (en, hi, ta)
            context: Conversation context
            
        Returns:
            Agent response dictionary
        """
        try:
            # If no client available, use demo mode
            if self.client is None:
                return self._demo_mode_response(text, language)
            
            # Get appropriate system prompt
            system_prompt = self.system_prompts.get(language, self.system_prompts['en'])
            
            # Build messages
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ]
            
            # Add context if available
            if context:
                context_msg = f"Previous context: {json.dumps(context)}"
                messages.insert(1, {"role": "assistant", "content": context_msg})
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=150,
                temperature=0.3
            )
            
            content = response.choices[0].message.content.strip()
            
            # Try to parse as JSON
            try:
                agent_response = json.loads(content)
            except:
                # If not JSON, create simple response
                agent_response = {
                    "intent": "general",
                    "action": None,
                    "parameters": {},
                    "response": content,
                    "requires_action": False
                }
                
        except Exception as e:
            logger.error(f"LLM processing failed: {str(e)}")
            return self._demo_mode_response(text, language)
        
        return agent_response
    
    def _demo_mode_response(self, text: str, language: str) -> Dict[str, Any]:
        """Demo mode response when OpenAI API is not available"""
        text_lower = text.lower().strip()
        
        # Enhanced keyword detection
        if any(word in text_lower for word in ['book', 'appointment', 'schedule', 'reserve', 'want', 'मुझे', 'बुक', 'புதிய']):
            return {
                "intent": "book_appointment",
                "action": "book_appointment",
                "parameters": {"date": "tomorrow", "time": "10:00 AM"},
                "response": "I can help you book an appointment for tomorrow at 10:00 AM. Would you like to confirm?",
                "requires_action": True
            }
        elif any(word in text_lower for word in ['cancel', 'remove', 'delete', 'stop', 'रद्द', 'ரத்து']):
            return {
                "intent": "cancel_appointment", 
                "action": "cancel_appointment",
                "parameters": {"appointment_id": "123"},
                "response": "I can help you cancel your appointment. Please confirm which appointment you'd like to cancel.",
                "requires_action": True
            }
        elif any(word in text_lower for word in ['check', 'available', 'slots', 'timing', 'when', 'जांच', 'சரிபார்க்க']):
            return {
                "intent": "check_availability",
                "action": "check_availability", 
                "parameters": {"doctor": "Dr. Smith"},
                "response": "I can check available appointment slots. Dr. Smith has openings tomorrow at 9:00 AM, 10:00 AM, and 2:00 PM.",
                "requires_action": True
            }
        elif any(word in text_lower for word in ['change', 'reschedule', 'move', 'different', 'बदलें', 'மாற்ற']):
            return {
                "intent": "reschedule_appointment",
                "action": "reschedule_appointment",
                "parameters": {"new_time": "2:00 PM", "date": "tomorrow"},
                "response": "I can help you reschedule your appointment to tomorrow at 2:00 PM. Would you like to confirm?",
                "requires_action": True
            }
        else:
            return {
                "intent": "general_inquiry",
                "action": None,
                "parameters": {},
                "response": "I'm here to help you with appointment booking. You can ask me to book, cancel, reschedule, or check appointment availability.",
                "requires_action": False
            }
    
    async def format_response_with_tool_result(self, agent_response: Dict[str, Any], tool_result: Dict[str, Any], language: str = "en") -> str:
        """
        Format agent response with tool execution result
        
        Args:
            agent_response: Original agent response
            tool_result: Result from tool execution
            language: Language code
            
        Returns:
            Formatted response string
        """
        try:
            if tool_result.get("success"):
                if agent_response["intent"] == "book_appointment":
                    return f"Your appointment has been successfully booked for {tool_result.get('date', 'tomorrow')} at {tool_result.get('time', '10:00 AM')}. Confirmation number: {tool_result.get('confirmation', '12345')}."
                elif agent_response["intent"] == "cancel_appointment":
                    return f"Your appointment has been successfully cancelled. Confirmation number: {tool_result.get('confirmation', '12345')}."
                elif agent_response["intent"] == "reschedule_appointment":
                    return f"Your appointment has been successfully rescheduled to {tool_result.get('date', 'tomorrow')} at {tool_result.get('time', '2:00 PM')}."
                elif agent_response["intent"] == "check_availability":
                    slots = tool_result.get("available_slots", ["9:00 AM", "10:00 AM", "2:00 PM"])
                    return f"Available appointment slots are: {', '.join(slots)}."
            else:
                return f"I'm sorry, but I couldn't complete that action. {tool_result.get('error', 'Please try again.')}"
                
        except Exception as e:
            logger.error(f"Response formatting failed: {str(e)}")
            return "I'm having trouble processing that request. Could you please repeat?"
