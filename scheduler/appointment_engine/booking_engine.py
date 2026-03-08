import logging
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import uuid

logger = logging.getLogger(__name__)

class BookingEngine:
    def __init__(self):
        """Initialize appointment booking engine"""
        self.appointments = {}
        self.doctors = {
            "Dr. Smith": {
                "id": "doc_smith",
                "specialization": "Cardiologist",
                "available_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                "working_hours": {"start": "09:00", "end": "17:00"},
                "appointment_duration": 30,  # minutes
                "break_times": ["12:00-13:00"]  # lunch break
            },
            "Dr. Johnson": {
                "id": "doc_johnson",
                "specialization": "General Physician",
                "available_days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                "working_hours": {"start": "08:00", "end": "16:00"},
                "appointment_duration": 20,
                "break_times": ["12:30-13:30"]
            },
            "Dr. Patel": {
                "id": "doc_patel",
                "specialization": "Pediatrician",
                "available_days": ["Monday", "Tuesday", "Thursday", "Friday"],
                "working_hours": {"start": "09:30", "end": "17:30"},
                "appointment_duration": 25,
                "break_times": ["13:00-14:00"]
            }
        }
        
        # Generate available slots
        self._generate_available_slots()
    
    def _generate_available_slots(self):
        """Generate available time slots for each doctor"""
        self.available_slots = {}
        
        for doctor_name, doctor_info in self.doctors.items():
            self.available_slots[doctor_name] = {}
            
            # Generate slots for next 7 days
            for day_offset in range(7):
                date = datetime.now() + timedelta(days=day_offset)
                date_str = date.strftime("%Y-%m-%d")
                day_name = date.strftime("%A")
                
                if day_name in doctor_info["available_days"]:
                    slots = self._generate_daily_slots(doctor_info, date_str)
                    self.available_slots[doctor_name][date_str] = slots
    
    def _generate_daily_slots(self, doctor_info: Dict, date_str: str) -> List[str]:
        """Generate available slots for a specific day"""
        slots = []
        start_time = datetime.strptime(f"{date_str} {doctor_info['working_hours']['start']}", "%Y-%m-%d %H:%M")
        end_time = datetime.strptime(f"{date_str} {doctor_info['working_hours']['end']}", "%Y-%m-%d %H:%M")
        duration = timedelta(minutes=doctor_info["appointment_duration"])
        
        current_time = start_time
        
        while current_time + duration <= end_time:
            # Check if slot conflicts with break times
            slot_str = current_time.strftime("%H:%M")
            slot_end = (current_time + duration).strftime("%H:%M")
            slot_range = f"{slot_str}-{slot_end}"
            
            is_break_time = False
            for break_time in doctor_info["break_times"]:
                break_start, break_end = break_time.split("-")
                if self._time_overlaps(slot_str, slot_end, break_start, break_end):
                    is_break_time = True
                    break
            
            if not is_break_time:
                slots.append(slot_str)
            
            current_time += duration
        
        return slots
    
    def _time_overlaps(self, start1: str, end1: str, start2: str, end2: str) -> bool:
        """Check if two time ranges overlap"""
        t1_start = datetime.strptime(start1, "%H:%M")
        t1_end = datetime.strptime(end1, "%H:%M")
        t2_start = datetime.strptime(start2, "%H:%M")
        t2_end = datetime.strptime(end2, "%H:%M")
        
        return t1_start < t2_end and t2_start < t1_end
    
    async def check_availability(self, doctor_name: str, date: str) -> Dict[str, Any]:
        """Check doctor availability for a specific date"""
        try:
            if doctor_name not in self.doctors:
                return {"success": False, "error": f"Doctor {doctor_name} not found"}
            
            if date not in self.available_slots[doctor_name]:
                return {"success": False, "error": f"No availability for {date}"}
            
            # Get all slots and filter out booked ones
            all_slots = self.available_slots[doctor_name][date]
            booked_slots = []
            
            for appointment_id, appointment in self.appointments.items():
                if (appointment["doctor"] == doctor_name and 
                    appointment["date"] == date and
                    appointment["status"] == "confirmed"):
                    booked_slots.append(appointment["time"])
            
            available_slots = [slot for slot in all_slots if slot not in booked_slots]
            
            return {
                "success": True,
                "doctor": doctor_name,
                "date": date,
                "available_slots": available_slots,
                "total_slots": len(all_slots),
                "booked_slots": len(booked_slots)
            }
            
        except Exception as e:
            logger.error(f"Failed to check availability: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def book_appointment(self, patient_id: str, doctor_name: str, date: str, time: str, notes: Optional[str] = None) -> Dict[str, Any]:
        """Book a new appointment"""
        try:
            # Check if doctor exists
            if doctor_name not in self.doctors:
                return {"success": False, "error": f"Doctor {doctor_name} not found"}
            
            # Check availability
            availability = await self.check_availability(doctor_name, date)
            if not availability["success"]:
                return availability
            
            if time not in availability["available_slots"]:
                return {"success": False, "error": f"Time {time} is not available"}
            
            # Check for double booking
            for appointment_id, appointment in self.appointments.items():
                if (appointment["doctor"] == doctor_name and 
                    appointment["date"] == date and 
                    appointment["time"] == time and
                    appointment["status"] == "confirmed"):
                    return {"success": False, "error": "This slot is already booked"}
            
            # Create appointment
            appointment_id = str(uuid.uuid4())[:8]
            appointment = {
                "id": appointment_id,
                "patient_id": patient_id,
                "doctor": doctor_name,
                "date": date,
                "time": time,
                "status": "confirmed",
                "notes": notes or "",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self.appointments[appointment_id] = appointment
            
            logger.info(f"Appointment booked: {appointment_id} for {patient_id} with {doctor_name} on {date} at {time}")
            
            return {
                "success": True,
                "appointment_id": appointment_id,
                "patient_id": patient_id,
                "doctor": doctor_name,
                "date": date,
                "time": time,
                "status": "confirmed"
            }
            
        except Exception as e:
            logger.error(f"Failed to book appointment: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def cancel_appointment(self, appointment_id: str) -> Dict[str, Any]:
        """Cancel an appointment"""
        try:
            if appointment_id not in self.appointments:
                return {"success": False, "error": "Appointment not found"}
            
            appointment = self.appointments[appointment_id]
            
            if appointment["status"] == "cancelled":
                return {"success": False, "error": "Appointment is already cancelled"}
            
            # Update status
            appointment["status"] = "cancelled"
            appointment["updated_at"] = datetime.now().isoformat()
            
            logger.info(f"Appointment cancelled: {appointment_id}")
            
            return {
                "success": True,
                "appointment_id": appointment_id,
                "status": "cancelled"
            }
            
        except Exception as e:
            logger.error(f"Failed to cancel appointment: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def reschedule_appointment(self, appointment_id: str, new_date: str, new_time: str) -> Dict[str, Any]:
        """Reschedule an appointment"""
        try:
            if appointment_id not in self.appointments:
                return {"success": False, "error": "Appointment not found"}
            
            appointment = self.appointments[appointment_id]
            
            if appointment["status"] == "cancelled":
                return {"success": False, "error": "Cannot reschedule cancelled appointment"}
            
            old_date = appointment["date"]
            old_time = appointment["time"]
            doctor_name = appointment["doctor"]
            
            # Check new availability
            availability = await self.check_availability(doctor_name, new_date)
            if not availability["success"]:
                return availability
            
            if new_time not in availability["available_slots"]:
                return {"success": False, "error": f"Time {new_time} is not available"}
            
            # Update appointment
            appointment["date"] = new_date
            appointment["time"] = new_time
            appointment["updated_at"] = datetime.now().isoformat()
            
            logger.info(f"Appointment rescheduled: {appointment_id} from {old_date} {old_time} to {new_date} {new_time}")
            
            return {
                "success": True,
                "appointment_id": appointment_id,
                "old_date": old_date,
                "old_time": old_time,
                "new_date": new_date,
                "new_time": new_time
            }
            
        except Exception as e:
            logger.error(f"Failed to reschedule appointment: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def get_appointment_details(self, appointment_id: str) -> Dict[str, Any]:
        """Get appointment details"""
        try:
            if appointment_id not in self.appointments:
                return {"success": False, "error": "Appointment not found"}
            
            appointment = self.appointments[appointment_id]
            
            return {
                "success": True,
                "appointment": appointment
            }
            
        except Exception as e:
            logger.error(f"Failed to get appointment details: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def get_patient_appointments(self, patient_id: str) -> Dict[str, Any]:
        """Get all appointments for a patient"""
        try:
            patient_appointments = []
            
            for appointment_id, appointment in self.appointments.items():
                if appointment["patient_id"] == patient_id:
                    patient_appointments.append(appointment)
            
            # Sort by date and time
            patient_appointments.sort(key=lambda x: (x["date"], x["time"]))
            
            return {
                "success": True,
                "patient_id": patient_id,
                "appointments": patient_appointments,
                "total_count": len(patient_appointments)
            }
            
        except Exception as e:
            logger.error(f"Failed to get patient appointments: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def get_doctor_schedule(self, doctor_name: str, date: str) -> Dict[str, Any]:
        """Get doctor's full schedule for a date"""
        try:
            if doctor_name not in self.doctors:
                return {"success": False, "error": f"Doctor {doctor_name} not found"}
            
            availability = await self.check_availability(doctor_name, date)
            if not availability["success"]:
                return availability
            
            # Get all appointments for the doctor on that date
            doctor_appointments = []
            for appointment_id, appointment in self.appointments.items():
                if (appointment["doctor"] == doctor_name and 
                    appointment["date"] == date and
                    appointment["status"] == "confirmed"):
                    doctor_appointments.append(appointment)
            
            return {
                "success": True,
                "doctor": doctor_name,
                "date": date,
                "doctor_info": self.doctors[doctor_name],
                "available_slots": availability["available_slots"],
                "booked_appointments": doctor_appointments,
                "total_slots": availability["total_slots"]
            }
            
        except Exception as e:
            logger.error(f"Failed to get doctor schedule: {str(e)}")
            return {"success": False, "error": str(e)}
