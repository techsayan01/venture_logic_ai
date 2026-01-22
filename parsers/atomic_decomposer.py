from openai import OpenAI
import os
import json
from models.schemas import ExtractedVariables
from dotenv import load_dotenv

load_dotenv()

class AtomicDecomposer:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        # Using GPT-4o-mini as per plan for high-speed extraction
        self.model = "gpt-4o-mini" 

    def decompose(self, text: str) -> ExtractedVariables:
        """
        Extracts atomic business variables from the provided text.
        """
        system_prompt = """
        You are an expert Venture Capital Analyst. Your job is to extract key business assumptions
        and variables from the provided startup pitch text.
        
        Extract the following:
        - Target Audience
        - Problem & Solution
        - Revenue Model & Pricing
        - Tech Stack
        - Competitors mentioned
        - CAC and LTV assumptions (if present, as numbers)
        - Cost structure (token costs, compute etc)
        - Moats/Defensibility claims
        
        Return the result as a strict JSON object matching the provided schema.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Analyze this pitch deck content:\n\n{text[:15000]}"} # Truncate to avoid context limits if huge
                ],
                response_format={"type": "json_object"},
                temperature=0.1
            )
            
            content = response.choices[0].message.content
            data = json.loads(content)
            
            # map keys to schema if needed, or rely on LLM to follow schema implicit in prompt
            # Ideally we'd use function calling or strict schema, but JSON mode with pydantic validation is good.
            # Let's validate it against our Pydantic model
            return ExtractedVariables(**data)
            
        except Exception as e:
            print(f"Error in atomic decomposition: {e}")
            # Return empty/partial model on failure
            return ExtractedVariables()
