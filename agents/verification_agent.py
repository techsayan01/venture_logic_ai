from .base_agent import BaseAgent
from typing import Dict, Any, List
import os
from exa_py import Exa
import asyncio

class VerificationAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        self.exa = Exa(api_key=os.getenv("EXA_API_KEY"))

    async def analyze(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates claims and finds competitors using Exa.ai.
        """
        claims = input_data.get("founder_claims", [])
        competitors_mentioned = input_data.get("competitors_mentioned", [])
        product_features = input_data.get("features", [])
        
        # Parallel search for competitors
        search_query = f"Startups similar to: {' '.join(product_features[:5])}"
        
        try:
            exa_response = self.exa.search_and_contents(
                search_query,
                type="neural",
                use_autoprompt=True,
                num_results=5,
                text=True
            )
            
            found_competitors = []
            if exa_response and exa_response.results:
                for result in exa_response.results:
                    found_competitors.append({
                        "name": result.title,
                        "url": result.url,
                        "summary": result.text[:200]
                    })
            
            # Use Gemini to compare found vs mentioned
            comparison_prompt = f"""
            Compare the Founder's Competitors ({competitors_mentioned}) 
            with Market Reality ({[c['name'] for c in found_competitors]}).
            
            Identify:
            1. Missed Competitors
            2. Feature Overlaps
            3. Market Saturation Level
            
            Return JSON: {{ "missing_competitors": [], "market_validity_score": 1-100, "analysis": "" }}
            """
            
            analysis = self.model.generate_content(
                comparison_prompt,
                generation_config={"response_mime_type": "application/json"}
            ).text
            
            import json
            analysis_json = json.loads(analysis)
            
            return {
                "market_data": found_competitors,
                "analysis": analysis_json
            }
            
        except Exception as e:
            return {"error": f"Verification failed: {str(e)}"}
