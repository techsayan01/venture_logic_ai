import pytest
import asyncio
from agents.workflows import Orchestrator
from unittest.mock import MagicMock, AsyncMock, patch

@pytest.mark.asyncio
async def test_full_pipeline_flow():
    """
    Tests the full orchestration flow with mocked agent responses 
    to verify data passing and VCS calculation.
    """
    # Mock input text
    sample_text = "Startup Pitch: We are Netflix for Cats. Subscription model $10/mo. Tech stack: Python, AWS."
    
    # Create orchestrator with mocked agents to avoid real API costs/latency during basic flow test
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
    
    # Mock Synthesis (Partial mock to test calculation logic inside it if we wanted, 
    # but let's mock the whole analyze for end-to-end flow check)
    # Actually, let's allow Synthesis to run its logic but mock the internal Gemini call
    orchestrator.synthesis.model.generate_content = MagicMock(return_value=MagicMock(text='{"defensibility_score": 40, "reasoning": "Weak moat"}'))
    
    # Run Pipeline
    result = await orchestrator.run_pipeline(sample_text)
    
    assert result["status"] == "success"
    report = result["report"]
    
    # VCS Check: (60*0.4 + 85*0.4 + 40*0.2) / 1.0 = 24 + 34 + 8 = 66
    assert report["vcs_score"] == 66.0
    assert report["components"]["market_validity"] == 60
    assert report["components"]["economic_viability"] == 85
    assert report["components"]["defensibility"] == 40
    
    print("\nPipeline Test Passed! VCS Score calculated correctly.")

if __name__ == "__main__":
    asyncio.run(test_full_pipeline_flow())
