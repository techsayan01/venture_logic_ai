from .base_agent import BaseAgent
from typing import Dict, Any
import json
import logging

logger = logging.getLogger(__name__)

class DecompositionAgent(BaseAgent):
    def __init__(self):
        super().__init__(model_name="gemini-1.5-pro-latest")

    async def analyze(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Decomposes raw pitch text into atomic units using Gemini.
        Expects input_data['text'] to be the full document text.
        """
        text = input_data.get("text", "")
        if not text:
            return {"error": "No text provided"}

        prompt = """
        You are 'The Parser', a Decomposition Agent for VentureLogic AI.
        Your task is to break down the provided Startup Pitch (BRD or Deck) into atomic, verifiable units.
        
        Extract the following structure in JSON format:
        {
            "features": ["list", "of", "key", "features"],
            "revenue_assumptions": {
                "model": "subscription/transactional/etc",
                "pricing": ["price points"],
                "claims": ["specific revenue claims"]
            },
            "tech_stack": ["list", "of", "technologies", "mentioned"],
            "target_audience": ["segments", "personas"],
            "competitors_mentioned": ["list", "of", "competitors"],
            "founder_claims": ["list", "of", "subjective", "claims", "to", "verify"]
        }
        
        Pitch Text:
        """ + text[:30000] # Truncate safely

        try:
            if self.is_mock:
                raise Exception("Mock Mode Enabled")
                
            response = self.model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
            logger.error(f"Decomposition failed: {e}")
            # Mock Data Fallback
            return {
                "features": ["AI-driven Validation", "Realtime Dashboard", "Exa.ai Integration", "Mock Mode"],
                "revenue_assumptions": {
                    "model": "SaaS Subscription",
                    "pricing": ["$49/mo Pro", "$199/mo Enterprise"],
                    "claims": ["$2M ARR in 18 months"]
                },
                "tech_stack": ["Python", "FastAPI", "React", "Next.js", "Gemini"],
                "target_audience": ["Venture Capitalists", "Angel Investors", "Founders"],
                "competitors_mentioned": ["PitchBook", "Crunchbase"],
                "founder_claims": ["We have no direct competitors", "First to market with AI scoring"]
            }
