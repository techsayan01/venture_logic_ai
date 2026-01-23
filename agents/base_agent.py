import os
import google.generativeai as genai
import requests
import json
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Configuration Logic
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
# Default to llama3 if not specified, but user can set OLLAMA_MODEL=deepseek-r1
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3") 

class OllamaWrapper:
    """
    Wrapper for Ollama to mimic Google GenAI's generate_content interface.
    """
    def __init__(self, model_name: str = OLLAMA_MODEL):
        self.model_name = model_name
        self.base_url = OLLAMA_BASE_URL

    def generate_content(self, prompt: str, generation_config: Optional[Dict] = None):
        """
        Mimics model.generate_content().text
        """
        try:
            url = f"{self.base_url}/api/generate"
            
            # Check if JSON mode is requested
            format_mode = ""
            if generation_config and generation_config.get("response_mime_type") == "application/json":
                format_mode = "json"
                
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "format": format_mode
            }
            
            response = requests.post(url, json=payload)
            response.raise_for_status()
            
            data = response.json()
            response_text = data.get("response", "")
            
            # Return an object that has a .text attribute/property
            class ResponseObj:
                def __init__(self, text):
                    self.text = text
            
            return ResponseObj(response_text)
            
        except Exception as e:
            logger.error(f"Ollama generation failed: {e}")
            raise e
            
    async def generate_content_async(self, prompt: str, generation_config: Optional[Dict] = None):
        # For simplicity in this wrapper, we'll call the sync method (Ollama local is fast enough)
        # In a real async app we'd use aiohttp
        return self.generate_content(prompt, generation_config)


class BaseAgent(ABC):
    def __init__(self, model_name: str = "gemini-1.5-pro-latest"):
        self.model_name = model_name
        self.is_mock = False
        self.provider = "unknown"
        
        # 1. Try Gemini
        if GOOGLE_API_KEY:
            try:
                genai.configure(api_key=GOOGLE_API_KEY)
                self.model = genai.GenerativeModel(model_name)
                self.provider = "gemini"
                return
            except Exception:
                pass
        
        # 2. Try Ollama (Local)
        # Simple check if Ollama is running
        try:
            res = requests.get(OLLAMA_BASE_URL)
            if res.status_code == 200:
                self.model = OllamaWrapper(model_name=OLLAMA_MODEL)
                self.provider = "ollama"
                print(f"[{self.__class__.__name__}] Connected to Local LLM: {OLLAMA_MODEL}")
                return
        except Exception:
            pass
            
        # 3. Fallback to Mock
        self.is_mock = True
        self.model = None
        self.provider = "mock"
        print(f"[{self.__class__.__name__}] Warning: No LLM Provider found (Gemini/Ollama). Running in MOCK MODE.")

        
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
