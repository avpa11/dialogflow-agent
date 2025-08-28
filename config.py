import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the Flask Dialogflow CX application."""
    
    # Flask configuration
    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-change-this-in-production')
    
    # Dialogflow CX configuration
    PROJECT_ID = os.environ.get('PROJECT_ID', 'YOUR-PROJECT-ID')
    LOCATION_ID = os.environ.get('LOCATION_ID', 'YOUR-LOCATION-ID')
    AGENT_ID = os.environ.get('AGENT_ID', 'YOUR-AGENT-ID')
    LANGUAGE_CODE = os.environ.get('LANGUAGE_CODE', 'en-us')
    
    # Google Cloud configuration
    GOOGLE_APPLICATION_CREDENTIALS = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
    
    # CORS configuration
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:3000,http://127.0.0.1:3000,http://localhost:5000,http://127.0.0.1:5000,https://alina-pak.web.app/').split(',')
    
    @classmethod
    def validate_config(cls):
        """Validate that all required configuration is set."""
        required_vars = ['PROJECT_ID', 'LOCATION_ID', 'AGENT_ID']
        missing_vars = []
        
        for var in required_vars:
            if getattr(cls, var) in ['YOUR-PROJECT-ID', 'YOUR-LOCATION-ID', 'YOUR-AGENT-ID']:
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required environment variables: {', '.join(missing_vars)}")
        
        if not cls.GOOGLE_APPLICATION_CREDENTIALS:
            print("Warning: GOOGLE_APPLICATION_CREDENTIALS not set. Make sure you have authenticated with gcloud.")
    
    @classmethod
    def get_agent_path(cls):
        """Get the full agent path for Dialogflow CX."""
        return f"projects/{cls.PROJECT_ID}/locations/{cls.LOCATION_ID}/agents/{cls.AGENT_ID}" 