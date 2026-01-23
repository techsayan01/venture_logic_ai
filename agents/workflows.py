from agents.decomposition_agent import DecompositionAgent
from agents.verification_agent import VerificationAgent
from agents.simulation_agent import SimulationAgent
from agents.synthesis_agent import SynthesisAgent
from scoring.logic_validator import LogicValidator
import asyncio
from typing import Dict, Any

class Orchestrator:
    def __init__(self):
        self.decomposition = DecompositionAgent()
        self.verification = VerificationAgent()
        self.simulation = SimulationAgent()
        self.synthesis = SynthesisAgent()
        self.validator = LogicValidator()

    async def run_pipeline(self, document_text: str) -> Dict[str, Any]:
        """
        Runs the full VentureLogic validation pipeline.
        1. Decompose
        2. Verify & Simulate (Parallel)
        3. Logic Validation (Hidden Killers)
        4. Synthesize
        """
        # Step 1: Decompose
        print("Starting Decomposition...")
        decomposition_data = await self.decomposition.analyze({"text": document_text})
        if "error" in decomposition_data:
            return {"status": "failed", "error": decomposition_data["error"]}
            
        print("Decomposition Complete. Starting Parallel Analysis...")
        
        # Step 2: Verification & Simulation (Parallel)
        verification_task = self.verification.analyze(decomposition_data)
        simulation_task = self.simulation.analyze(decomposition_data)
        
        verification_results, simulation_results = await asyncio.gather(
            verification_task, 
            simulation_task
        )
        
        # Step 3: Logic Validation
        print("Checking for Hidden Killers...")
        logic_failures = self.validator.validate(decomposition_data, simulation_results)
        
        print("Analysis Complete. Synthesizing...")
        
        # Step 4: Synthesis
        synthesis_input = {
            "decomposition_data": decomposition_data,
            "verification_results": verification_results,
            "simulation_results": simulation_results,
            "logic_failures": logic_failures
        }
        
        final_report = await self.synthesis.analyze(synthesis_input)
        
        # Attach logic failures and raw agent results to the final report explicitly for frontend
        final_report["logic_failures"] = logic_failures
        final_report["verification_results"] = verification_results
        final_report["simulation_results"] = simulation_results
        
        return {
            "status": "success",
            "report": final_report
        }
