# notifications/sms.py
import logging
from typing import Dict, Optional
from django.conf import settings
import requests
from phonenumber_field.phonenumber import PhoneNumber

logger = logging.getLogger(__name__)

class SMSBackend:
    """Base SMS backend class"""
    
    def send_sms(self, phone: PhoneNumber, message: str) -> Dict[str, str]:
        raise NotImplementedError("Subclasses must implement send_sms method")

class ConsoleSMS(SMSBackend):
    """Development SMS backend that logs to console"""
    
    def send_sms(self, phone: PhoneNumber, message: str) -> Dict[str, str]:
        logger.info(f"SMS to {phone}: {message}")
        print(f"SMS to {phone}: {message}")  # Also print to console for development
        return {"status": "success", "message": "SMS logged to console"}

class KavenegarSMS(SMSBackend):
    """Kavenegar SMS provider backend"""
    
    def __init__(self):
        self.api_key = getattr(settings, 'KAVENEGAR_API_KEY', '')
        self.base_url = "https://api.kavenegar.com/v1/"
    
    def send_sms(self, phone: PhoneNumber, message: str) -> Dict[str, str]:
        if not self.api_key:
            logger.error("Kavenegar API key not configured")
            return {"status": "error", "message": "API key not configured"}
        
        # Ensure phone number is in international format
        international_phone = phone.as_international.replace(' ', '')
        
        url = f"{self.base_url}{self.api_key}/sms/send.json"
        payload = {
            'receptor': international_phone,
            'message': message,
        }
        
        try:
            response = requests.post(url, data=payload, timeout=10)
            response.raise_for_status()
            result = response.json()
            
            if result.get('return', {}).get('status') == 200:
                logger.info(f"SMS sent successfully to {international_phone}")
                return {"status": "success", "message_id": str(result.get('entries', [{}])[0].get('messageid', ''))}
            else:
                logger.error(f"Kavenegar API error: {result}")
                return {"status": "error", "message": result.get('return', {}).get('message', 'Unknown error')}
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Kavenegar SMS sending failed: {e}")
            return {"status": "error", "message": str(e)}

class MelipayamakSMS(SMSBackend):
    """Melipayamak SMS provider backend"""
    
    def __init__(self):
        self.api_key = getattr(settings, 'MELIPAYAMAK_API_KEY', '')
        self.base_url = "https://rest.payamak-panel.com/api/SendSMS"
    
    def send_sms(self, phone: PhoneNumber, message: str) -> Dict[str, str]:
        if not self.api_key:
            logger.error("Melipayamak API key not configured")
            return {"status": "error", "message": "API key not configured"}
        
        international_phone = phone.as_international.replace(' ', '')
        
        payload = {
            'username': self.api_key,  # Adjust based on actual API requirements
            'password': self.api_key,  # Adjust based on actual API requirements
            'to': international_phone,
            'text': message,
            'isFlash': False,
        }
        
        try:
            response = requests.post(self.base_url, data=payload, timeout=10)
            response.raise_for_status()
            # Adjust response handling based on actual API response format
            return {"status": "success", "message": "SMS sent via Melipayamak"}
        except requests.exceptions.RequestException as e:
            logger.error(f"Melipayamak SMS sending failed: {e}")
            return {"status": "error", "message": str(e)}

def get_sms_backend() -> SMSBackend:
    """Get the configured SMS backend"""
    backend_class = getattr(settings, 'SMS_BACKEND', 'notifications.sms.ConsoleSMS')
    
    # Import the backend class dynamically
    module_path, class_name = backend_class.rsplit('.', 1)
    module = __import__(module_path, fromlist=[class_name])
    backend_class = getattr(module, class_name)
    
    return backend_class()

def send_sms(phone: PhoneNumber, message: str) -> Dict[str, str]:
    """Send SMS using configured backend"""
    backend = get_sms_backend()
    return backend.send_sms(phone, message)
