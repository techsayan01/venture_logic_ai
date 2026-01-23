from .base_agent import BaseAgent
from typing import Dict, Any, List
import os
from exa_py import Exa
import asyncio

class VerificationAgent(BaseAgent):
    def __init__(self):
        super().__init__()
        api_key = os.getenv("EXA_API_KEY")
        if api_key:
            self.exa = Exa(api_key=api_key)
        else:
            self.exa = None
            print("WARNING: EXA_API_KEY not found. Verification Agent running in MOCK mode.")

    async def analyze(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates claims and finds competitors using Exa.ai.
        """
        competitors_mentioned = input_data.get("competitors_mentioned", [])
        product_features = input_data.get("features", [])
        
        found_competitors = []

        if self.exa:
            # Real Exa Search
            search_query = f"Startups similar to: {' '.join(product_features[:5])}"
            try:
                exa_response = self.exa.search_and_contents(
                    search_query,
                    type="neural",
                    use_autoprompt=True,
                    num_results=5,
                    text=True
                )
                if exa_response and exa_response.results:
                    for result in exa_response.results:
                        found_competitors.append({
                            "name": result.title,
                            "url": result.url,
                            "summary": result.text[:200]
                        })
            except Exception as e:
                return {"error": f"Exa Verification failed: {str(e)}"}
        else:
            # Mock Data for testing without Exa key
            found_competitors = [
                {"name": "MockCompetitor A", "url": "https://example.com/a", "summary": "Similar feature set provider."},
                {"name": "MockCompetitor B", "url": "https://example.com/b", "summary": "Direct competitor in the same space."}
            ]

        try:
            # Use Gemini to compare found vs mentioned
            if self.is_mock:
                raise Exception("Mock Mode Enabled")

            comparison_prompt = f"""
            Compare the Founder's Competitors ({competitors_mentioned}) 
            with Market Reality ({[c['name'] for c in found_competitors]}).
            
            Identify:
            1. Missed Competitors
            2. Feature Overlaps
            3. Market Saturation Level
            
            Return JSON: {{ "missing_competitors": [], "market_validity_score": 1-100, "analysis": "" }}
            """
            
            # Using async generation if available
            response = self.model.generate_content(
                comparison_prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            
            import json
            analysis_json = json.loads(response.text)
            
            return {
                "market_data": found_competitors,
                "analysis": analysis_json
            }
            
        except Exception as e:
            # Mock Analysis Fallback
            return {
                "market_data": found_competitors,
                "analysis": {
                    "missing_competitors": ["Netflix for Dogs"],
                    "market_validity_score": 75,
                    "analysis": "The market is niche but growing. Founder missed indirect competitors in the pet entertainment space."
                }
            }
            
        except Exception as e:
            return {"error": f"Verification Analysis failed: {str(e)}"}
