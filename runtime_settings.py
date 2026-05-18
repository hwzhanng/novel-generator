# Runtime Settings Manager
# This module manages runtime settings from Streamlit session_state

class RuntimeSettings:
    """Singleton class to manage runtime settings"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.thinking_level = "low"  # Default
            cls._instance.temperature = 1.0
            cls._instance.model_choice = "pro"  # "pro" or "flash"
        return cls._instance
    
    def update_from_session_state(self, session_state):
        """Update settings from Streamlit session_state"""
        if hasattr(session_state, 'thinking_level'):
            self.thinking_level = "low" if session_state.thinking_level == "低" else "high"
        if hasattr(session_state, 'temperature'):
            self.temperature = session_state.temperature
        if hasattr(session_state, 'model_choice'):
            self.model_choice = "flash" if "Flash" in session_state.model_choice else "pro"
    
    def get_thinking_level(self):
        return self.thinking_level
    
    def get_temperature(self):
        return self.temperature
    
    def get_model_choice(self):
        return self.model_choice

# Global instance
runtime_settings = RuntimeSettings()
