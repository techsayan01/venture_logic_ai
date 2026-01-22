from agents.decomposition_agent import DecompositionAgent
from agents.verification_agent import VerificationAgent
from agents.simulation_agent import SimulationAgent
from agents.synthesis_agent import SynthesisAgent
import asyncio
from typing import Dict, Any

class Orchestrator:
    def __init__(self):
        self.decomposition = DecompositionAgent()
        self.verification = VerificationAgent()
        self.simulation = SimulationAgent()
        self.synthesis = SynthesisAgent()

    async def run_pipeline(self, document_text: str) -> Dict[str, Any]:
        """
        Runs the full VentureLogic validation pipeline.
        1. Decompose
        2. Verify & Simulate (Parallel)
        3. Synthesize
        """
        # Step 1: Decompose
        print("Starting Decomposition...")
        decomposition_data = await self.decomposition.analyze({"text": document_text})
        if "error" in decomposition_data:
            return {"status": "failed", "error": decomposition_data["error"]}
            
        print("Decomposition Complete. Starting Parallel Analysis...")
        
        # Step 2: Verification & Simulation (Parallel)
        # Both need the output from decomposition
        verification_task = self.verification.analyze(decomposition_data)
        simulation_task = self.simulation.analyze(decomposition_data)
        
        verification_results, simulation_results = await asyncio.gather(
            verification_task, 
            simulation_task
        )
        
        print("Analysis Complete. Synthesizing...")
        
        # Step 3: Synthesis
        synthesis_input = {
            "decomposition_data": decomposition_data,
            "verification_results": verification_results,
            "simulation_results": simulation_results
        }
        
        final_report = await self.synthesis.analyze(synthesis_input)
        
        return {
            "status": "success",
            "report": final_report,
            "raw_data": synthesis_input
        }
