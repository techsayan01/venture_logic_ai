import pytest
import asyncio
from unittest.mock import MagicMock, AsyncMock, patch
import os

# Set dummy keys BEFORE importing agents that might check them at module level or init
os.environ["GOOGLE_API_KEY"] = "dummy_key"
os.environ["EXA_API_KEY"] = "dummy_key"
os.environ["CLOUD_ZERO_API_KEY"] = "dummy_key"

# Now import
from agents.workflows import Orchestrator

@pytest.mark.asyncio
async def test_full_pipeline_flow():
    """
    Tests the full orchestration flow with mocked agent responses 
    to verify data passing and VCS calculation.
    """
    # Mock input text
    sample_text = "Startup Pitch: We are Netflix for Cats. Subscription model $10/mo. Tech stack: Python, AWS."
    
    # Patch the underlying clients to prevent any real network attempts or validation errors during init
    with patch("agents.verification_agent.Exa"), \
         patch("agents.base_agent.genai.GenerativeModel"):
        
        # Create orchestrator
        orchestrator = Orchestrator()
        
        # Mock Decomposition
        orchestrator.decomposition.analyze = AsyncMock(return_value={
            "features": ["Cat videos"],
            "revenue_assumptions": {"model": "subscription", "pricing": ["$10"]},
            "tech_stack": ["Python", "AWS"],
            "target_audience": ["Cat owners"],
            "competitors_mentioned": ["YouTube"],
            "founder_claims": ["We have no competition"]
        })
        
        # Mock Verification
        orchestrator.verification.analyze = AsyncMock(return_value={
            "market_data": [{"name": "CatFlix", "url": "catflix.com"}],
            "analysis": {"market_validity_score": 60}
        })
        
        # Mock Simulation
        orchestrator.simulation.analyze = AsyncMock(return_value={
            "cost_per_user": 2.0,
            "margin_percent": 80.0,
            "economic_viability_score": 85,
            "risks": []
        })
        
        # Mock Synthesis internal calls
        # We want to test synthesis logic, but mock the LLM call inside it
        # The SynthesisAgent uses self.model.generate_content
        orchestrator.synthesis.model.generate_content = MagicMock(return_value=MagicMock(text='{"defensibility_score": 40, "reasoning": "Weak moat"}'))
        
        # Run Pipeline
        result = await orchestrator.run_pipeline(sample_text)
        
        assert result["status"] == "success"
        report = result["report"]
        
        # VCS Check: (60*0.4 + 85*0.4 + 40*0.2) / 1.0 = 24 + 34 + 8 = 66
        # Note: formatting might cause float precision issues, so generally use pytest.approx
        # But our simple integers should be fine.
        assert report["vcs_score"] == 66.0
        assert report["components"]["market_validity"] == 60
        assert report["components"]["economic_viability"] == 85
        assert report["components"]["defensibility"] == 40
        
        # Logic Validator Check
        # Since margin is 80%, there should be no "Negative Unit Economics" failure
        assert "logic_failures" in report
        assert len(report["logic_failures"]) == 0
        
        print("\nPipeline Test Passed! VCS Score calculated correctly.")

if __name__ == "__main__":
    asyncio.run(test_full_pipeline_flow())
