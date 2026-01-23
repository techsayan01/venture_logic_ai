from .base_agent import BaseAgent
from typing import Dict, Any
import json

class SimulationAgent(BaseAgent):
    def __init__(self):
        super().__init__()

    async def analyze(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulates unit economics and COGS.
        """
        tech_stack = input_data.get("tech_stack", [])
        revenue_model = input_data.get("revenue_assumptions", {})
        
        # Mocking CloudZero/pricing data for now
        # In real implementation, this would query a pricing API
        
        prompt = f"""
        You are 'The Economist'. Calculate the unit economics for a startup with:
        Tech Stack: {tech_stack}
        Revenue Model: {revenue_model}
        
        Estimate:
        1. Infrastructure Cost per User (Monthly) - Assume standard AWS/GCP rates (2026 pricing).
        2. Break-even User Count.
        3. Gross Margin %.
        
        If 'LLM' or 'AI' is in the tech stack, assume high inference costs ($0.01 per transaction).
        
        Return JSON: 
        {{
            "cost_per_user": float,
            "margin_percent": float,
            "economic_viability_score": 1-100,
            "risks": ["list of economic risks"]
        }}
        """
        
        try:
            if self.is_mock:
                raise Exception("Mock Mode Enabled")

            response = self.model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            return json.loads(response.text)
        except Exception as e:
             # Mock Simulation Fallback
            return {
                "cost_per_user": 2.50,
                "margin_percent": 65.0,
                "economic_viability_score": 80,
                "risks": ["High bandwidth costs initially", "CAC might rise with saturation"]
            }
