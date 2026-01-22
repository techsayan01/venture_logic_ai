import os
import google.generativeai as genai
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod
from dotenv import load_dotenv

load_dotenv()

# Configure GenAI at module level
genai.configure(api_key=os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"))

class BaseAgent(ABC):
    def __init__(self, model_name: str = "gemini-1.5-pro-latest"):
        self.model_name = model_name
        self.model = genai.GenerativeModel(model_name)
        
    @abstractmethod
    async def analyze(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main analysis method for the agent.
        """
        pass

    def _create_system_prompt(self, role: str, context: str) -> str:
        return f"""
        Role: {role}
        Context: {context}
        
        Output Requirements: 
        - Return strictly structured JSON where appropriate.
        - Back every claim with a potential search query if exact citation isn't possible yet.
        """
