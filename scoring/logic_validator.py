from typing import Dict, Any, List
from models.schemas import ExtractedVariables

class LogicValidator:
    def validate(self, extracted_data: Dict[str, Any], simulation_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Runs rule-based validation to find 'Hidden Killers'.
        Returns a list of critical failures.
        """
        failures = []
        
        # Rule 1: Negative Margins
        margin = simulation_results.get("margin_percent", 0)
        cost_per_user = simulation_results.get("cost_per_user", 0)
        
        revenue_assumptions = extracted_data.get("revenue_assumptions", {})
        # Simplified parsing of pricing for heuristic check
        # In production this would be more robust extraction
        
        if margin < 0:
            failures.append({
                "severity": "CRITICAL",
                "title": "Negative Unit Economics",
                "description": f"Cost per user (${cost_per_user}) exceeds estimated revenue. Margin is {margin}%."
            })
            
        # Rule 2: Token Cost Death Spiral (AI specific)
        tech_stack = extracted_data.get("tech_stack", [])
        tech_str = " ".join(tech_stack).lower()
        if "llm" in tech_str or "gpt" in tech_str:
            if cost_per_user < 0.05: # Suspiciously low for LLM app
                failures.append({
                    "severity": "HIGH",
                    "title": "Unrealistic AI Cost Assumptions",
                    "description": "Projected inference costs seem underestimated for an LLM-based application."
                })

        # Rule 3: No Competitors Claim
        founder_claims = extracted_data.get("founder_claims", [])
        for claim in founder_claims:
            if "no competitor" in claim.lower() or "first to market" in claim.lower():
                failures.append({
                    "severity": "MEDIUM",
                    "title": "Unverified First-Mover Claim",
                    "description": "Claiming 'no competitors' is rarely true. Check Verification Agent results for indirect competitors."
                })

        return failures
