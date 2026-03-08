import logging
import asyncio
from typing import Dict, Any
from datetime import datetime, timedelta
import uuid

logger = logging.getLogger(__name__)

class AppointmentTools:
    def __init__(self):
        """Initialize appointment tools"""
        # In-memory storage for demo purposes
        self.appointments = {}
        self.doctor_availability = {
            "Dr. Smith": {
                "tomorrow": ["9:00 AM", "10:00 AM", "2:00 PM", "4:00 PM"],
                "today": ["11:00 AM", "3:00 PM"]
            },
            "Dr. Johnson": {
                "tomorrow": ["8:00 AM", "11:00 AM", "1:00 PM", "3:00 PM"],
                "today": ["9:00 AM", "2:00 PM"]
            },
            "Dr. Patel": {
                "tomorrow": ["10:00 AM", "12:00 PM", "4:00 PM"],
                "today": ["8:00 AM", "1:00 PM", "4:00 PM"]
            }
        }
        
    async def execute_action(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute appointment-related action
        
        Args:
            action: Action to execute
            parameters: Action parameters
            
        Returns:
            Action result
        """
        try:
            if action == "book_appointment":
                return await self._book_appointment(parameters)
            elif action == "cancel_appointment":
                return await self._cancel_appointment(parameters)
            elif action == "reschedule_appointment":
                return await self._reschedule_appointment(parameters)
            elif action == "check_availability":
                return await self._check_availability(parameters)
            elif action == "get_appointment_details":
                return await self._get_appointment_details(parameters)
            else:
                return {"success": False, "error": f"Unknown action: {action}"}
                
        except Exception as e:
            logger.error(f"Tool execution failed: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _book_appointment(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Book a new appointment"""
        try:
            doctor = params.get("doctor", "Dr. Smith")
            date = params.get("date", "tomorrow")
            time = params.get("time", "10:00 AM")
            
            # Check availability
            if doctor not in self.doctor_availability:
                return {"success": False, "error": f"Doctor {doctor} not found"}
            
            if date not in self.doctor_availability[doctor]:
                return {"success": False, "error": f"No availability for {date}"}
            
            if time not in self.doctor_availability[doctor][date]:
                return {"success": False, "error": f"Time {time} not available"}
            
            # Create appointment
            appointment_id = str(uuid.uuid4())[:8]
            appointment = {
                "id": appointment_id,
                "doctor": doctor,
                "date": date,
                "time": time,
                "status": "confirmed",
                "created_at": datetime.now().isoformat()
            }
            
            self.appointments[appointment_id] = appointment
            
            # Remove time from availability
            self.doctor_availability[doctor][date].remove(time)
            
            logger.info(f"Appointment booked: {appointment_id}")
            
            return {
                "success": True,
                "appointment_id": appointment_id,
                "confirmation": appointment_id,
                "doctor": doctor,
                "date": date,
                "time": time
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _cancel_appointment(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Cancel an existing appointment"""
        try:
            appointment_id = params.get("appointment_id")
            
            if not appointment_id or appointment_id not in self.appointments:
                return {"success": False, "error": "Appointment not found"}
            
            appointment = self.appointments[appointment_id]
            
            # Add time back to availability
            doctor = appointment["doctor"]
            date = appointment["date"]
            time = appointment["time"]
            
            if doctor in self.doctor_availability and date in self.doctor_availability[doctor]:
                if time not in self.doctor_availability[doctor][date]:
                    self.doctor_availability[doctor][date].append(time)
            
            # Remove appointment
            del self.appointments[appointment_id]
            
            logger.info(f"Appointment cancelled: {appointment_id}")
            
            return {
                "success": True,
                "confirmation": appointment_id,
                "message": "Appointment successfully cancelled"
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _reschedule_appointment(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Reschedule an existing appointment"""
        try:
            appointment_id = params.get("appointment_id")
            new_date = params.get("date", "tomorrow")
            new_time = params.get("time", "2:00 PM")
            
            if not appointment_id or appointment_id not in self.appointments:
                return {"success": False, "error": "Appointment not found"}
            
            appointment = self.appointments[appointment_id]
            old_doctor = appointment["doctor"]
            old_date = appointment["date"]
            old_time = appointment["time"]
            
            # Check new availability
            if old_doctor not in self.doctor_availability:
                return {"success": False, "error": f"Doctor {old_doctor} not found"}
            
            if new_date not in self.doctor_availability[old_doctor]:
                return {"success": False, "error": f"No availability for {new_date}"}
            
            if new_time not in self.doctor_availability[old_doctor][new_date]:
                return {"success": False, "error": f"Time {new_time} not available"}
            
            # Add old time back to availability
            if old_date in self.doctor_availability[old_doctor]:
                if old_time not in self.doctor_availability[old_doctor][old_date]:
                    self.doctor_availability[old_doctor][old_date].append(old_time)
            
            # Remove new time from availability
            self.doctor_availability[old_doctor][new_date].remove(new_time)
            
            # Update appointment
            appointment["date"] = new_date
            appointment["time"] = new_time
            appointment["updated_at"] = datetime.now().isoformat()
            
            logger.info(f"Appointment rescheduled: {appointment_id}")
            
            return {
                "success": True,
                "appointment_id": appointment_id,
                "confirmation": appointment_id,
                "doctor": old_doctor,
                "date": new_date,
                "time": new_time
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _check_availability(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Check doctor availability"""
        try:
            doctor = params.get("doctor", "Dr. Smith")
            date = params.get("date", "tomorrow")
            
            if doctor not in self.doctor_availability:
                return {"success": False, "error": f"Doctor {doctor} not found"}
            
            if date not in self.doctor_availability[doctor]:
                return {"success": False, "error": f"No availability for {date}"}
            
            available_slots = self.doctor_availability[doctor][date]
            
            return {
                "success": True,
                "doctor": doctor,
                "date": date,
                "available_slots": available_slots
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _get_appointment_details(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get appointment details"""
        try:
            appointment_id = params.get("appointment_id")
            
            if not appointment_id or appointment_id not in self.appointments:
                return {"success": False, "error": "Appointment not found"}
            
            appointment = self.appointments[appointment_id]
            
            return {
                "success": True,
                "appointment": appointment
            }
            
        except Exception as e:
            return {"success": False, "error": str(e)}
