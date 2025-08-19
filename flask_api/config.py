import os
import json
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class APIConfig:
    """Configuration management for Flask API"""
    
    def __init__(self):
        self.config_dir = self._get_config_dir()
        self.config_file = self.config_dir / "api_config.json"
        self._ensure_config_dir()
    
    def _get_config_dir(self):
        """Get configuration directory"""
        # Use environment variable or default to current directory
        config_path = os.environ.get('CONFIG_DIR', './config')
        return Path(config_path)
    
    def _ensure_config_dir(self):
        """Create config directory if it doesn't exist"""
        self.config_dir.mkdir(parents=True, exist_ok=True)
    
    def get_openai_api_key(self):
        """Get OpenAI API key"""
        return os.environ.get('OPENAI_API_KEY')
    
    def get_redis_url(self):
        """Get Redis URL for session storage"""
        return os.environ.get('REDIS_URL', 'redis://localhost:6379')
    
    def get_secret_key(self):
        """Get Flask secret key"""
        return os.environ.get('SECRET_KEY', 'super-sudoku-development-key')
    
    def get_debug_mode(self):
        """Get debug mode setting"""
        return os.environ.get('DEBUG', 'False').lower() == 'true'
    
    def get_port(self):
        """Get port number"""
        return int(os.environ.get('PORT', 5000))
    
    def get_pdf_path(self):
        """Get path to solving_sudoku.pdf"""
        # Look for PDF in parent directory (where the desktop app files are)
        parent_dir = Path(__file__).parent.parent
        pdf_path = parent_dir / "solving_sudoku.pdf"
        if pdf_path.exists():
            return pdf_path
        
        # Fallback to current directory
        return Path("./solving_sudoku.pdf")
    
    def load_config(self):
        """Load configuration from JSON file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                pass
        return {}
    
    def save_config(self, config_data):
        """Save configuration to JSON file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(config_data, f, indent=2)
        except IOError as e:
            print(f"Error saving config: {e}")

# Global config instance
api_config = APIConfig()