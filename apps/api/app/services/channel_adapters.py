"""
Channel Adapters
"""
from abc import ABC, abstractmethod
from typing import Dict, Any


class ChannelAdapter(ABC):
    @abstractmethod
    def send_message(self, recipient: str, message: str) -> bool:
        pass
    
    @abstractmethod
    def receive_message(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        pass


class WebsiteChannelAdapter(ChannelAdapter):
    def send_message(self, recipient: str, message: str) -> bool:
        return True
    
    def receive_message(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "external_user_id": payload.get("user_id"),
            "text": payload.get("message"),
            "channel": "WEBSITE"
        }


class WhatsAppChannelAdapter(ChannelAdapter):
    def __init__(self, phone_number_id: str, access_token: str):
        self.phone_number_id = phone_number_id
        self.access_token = access_token
        self.base_url = "https://graph.facebook.com/v18.0"
    
    def send_message(self, recipient: str, message: str) -> bool:
        import httpx
        
        url = f"{self.base_url}/{self.phone_number_id}/messages"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
        data = {
            "messaging_product": "whatsapp",
            "to": recipient,
            "text": {"body": message}
        }
        
        try:
            response = httpx.post(url, headers=headers, json=data)
            return response.status_code == 200
        except Exception:
            return False
    
    def receive_message(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        entry = payload.get("entry", [{}])[0]
        changes = entry.get("changes", [{}])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [{}])
        
        if messages:
            message = messages[0]
            return {
                "external_user_id": message.get("from"),
                "text": message.get("text", {}).get("body"),
                "channel": "WHATSAPP"
            }
        
        return {}


class TelegramChannelAdapter(ChannelAdapter):
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
    
    def send_message(self, recipient: str, message: str) -> bool:
        import httpx
        
        url = f"{self.base_url}/sendMessage"
        data = {
            "chat_id": recipient,
            "text": message
        }
        
        try:
            response = httpx.post(url, json=data)
            return response.status_code == 200
        except Exception:
            return False
    
    def receive_message(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        message = payload.get("message", {})
        return {
            "external_user_id": str(message.get("from", {}).get("id")),
            "text": message.get("text"),
            "channel": "TELEGRAM"
        }
