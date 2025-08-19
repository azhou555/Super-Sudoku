import requests
import json
from typing import Optional, Dict, Any, List
from config import config

class APIService:
    """Service for communicating with Flask API backend"""
    
    def __init__(self):
        self.base_url = config.get_api_base_url()
        self.user_id = None
        self.session = requests.Session()
        self.session.timeout = 10  # 10 second timeout
        self._connected = False
        self._ai_available = False
    
    def is_connected(self) -> bool:
        """Check if connected to API"""
        return self._connected
    
    def is_ai_available(self) -> bool:
        """Check if AI features are available via API"""
        return self._connected and self._ai_available
    
    def test_connection(self) -> bool:
        """Test connection to Flask API"""
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                self._connected = True
                self._ai_available = data.get('ai_available', False)
                return True
        except (requests.RequestException, json.JSONDecodeError, KeyError):
            pass
        
        self._connected = False
        self._ai_available = False
        return False
    
    def create_session(self) -> bool:
        """Create a new user session"""
        if not self._connected:
            return False
        
        try:
            response = self.session.post(f"{self.base_url}/session")
            if response.status_code == 200:
                data = response.json()
                self.user_id = data.get('user_id')
                return self.user_id is not None
        except (requests.RequestException, json.JSONDecodeError):
            pass
        
        return False
    
    def generate_puzzle(self, difficulty: float) -> Optional[List[List[int]]]:
        """Generate a new puzzle via API"""
        if not self._connected or not self.user_id:
            return None
        
        try:
            payload = {
                'user_id': self.user_id,
                'difficulty': difficulty
            }
            response = self.session.post(f"{self.base_url}/puzzle/new", json=payload)
            if response.status_code == 200:
                data = response.json()
                return data.get('puzzle')
        except (requests.RequestException, json.JSONDecodeError):
            pass
        
        return None
    
    def validate_move(self, row: int, col: int, value: int, board: List[List[int]]) -> Optional[bool]:
        """Validate a move via API"""
        if not self._connected or not self.user_id:
            return None
        
        try:
            payload = {
                'user_id': self.user_id,
                'row': row,
                'col': col,
                'value': value,
                'board': board
            }
            response = self.session.post(f"{self.base_url}/puzzle/validate", json=payload)
            if response.status_code == 200:
                data = response.json()
                return data.get('valid')
        except (requests.RequestException, json.JSONDecodeError):
            pass
        
        return None
    
    def check_completion(self, board: List[List[int]]) -> Optional[Dict[str, bool]]:
        """Check puzzle completion via API"""
        if not self._connected or not self.user_id:
            return None
        
        try:
            payload = {
                'user_id': self.user_id,
                'board': board
            }
            response = self.session.post(f"{self.base_url}/puzzle/check-completion", json=payload)
            if response.status_code == 200:
                return response.json()
        except (requests.RequestException, json.JSONDecodeError):
            pass
        
        return None
    
    def get_hint(self) -> Optional[Dict[str, Any]]:
        """Get AI hint via API"""
        if not self._connected or not self.user_id or not self._ai_available:
            return None
        
        try:
            payload = {'user_id': self.user_id}
            response = self.session.post(f"{self.base_url}/hint", json=payload)
            if response.status_code == 200:
                return response.json()
        except (requests.RequestException, json.JSONDecodeError):
            pass
        
        return None
    
    def send_chat_message(self, message: str) -> Optional[str]:
        """Send chat message to AI via API"""
        if not self._connected or not self.user_id or not self._ai_available:
            return None
        
        try:
            payload = {
                'user_id': self.user_id,
                'message': message
            }
            response = self.session.post(f"{self.base_url}/chat", json=payload)
            if response.status_code == 200:
                data = response.json()
                return data.get('response')
        except (requests.RequestException, json.JSONDecodeError):
            pass
        
        return None
    
    def get_chat_history(self) -> Optional[List[Dict[str, Any]]]:
        """Get chat history via API"""
        if not self._connected or not self.user_id:
            return None
        
        try:
            response = self.session.get(f"{self.base_url}/chat/history/{self.user_id}")
            if response.status_code == 200:
                data = response.json()
                return data.get('chat_history', [])
        except (requests.RequestException, json.JSONDecodeError):
            pass
        
        return None
    
    def clear_chat_history(self) -> bool:
        """Clear chat history via API"""
        if not self._connected or not self.user_id:
            return False
        
        try:
            response = self.session.post(f"{self.base_url}/chat/clear/{self.user_id}")
            return response.status_code == 200
        except requests.RequestException:
            pass
        
        return False
    
    def get_theme(self) -> Optional[str]:
        """Get user theme preference via API"""
        if not self._connected or not self.user_id:
            return None
        
        try:
            response = self.session.get(f"{self.base_url}/theme/{self.user_id}")
            if response.status_code == 200:
                data = response.json()
                return data.get('theme')
        except (requests.RequestException, json.JSONDecodeError):
            pass
        
        return None
    
    def set_theme(self, theme: str) -> bool:
        """Set user theme preference via API"""
        if not self._connected or not self.user_id:
            return False
        
        try:
            payload = {
                'user_id': self.user_id,
                'theme': theme
            }
            response = self.session.post(f"{self.base_url}/theme", json=payload)
            return response.status_code == 200
        except (requests.RequestException, json.JSONDecodeError):
            pass
        
        return False

# Global API service instance
api_service = APIService()