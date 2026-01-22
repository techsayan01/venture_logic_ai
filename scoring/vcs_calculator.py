class VCSCalculator:
    def calculate(self, m_v: float, e_v: float, d_v: float, risk_multiplier: float = 1.0) -> float:
        """
        Calculates Venture Confidence Score (VCS).
        Formula: ((Mv * 0.4) + (Ev * 0.4) + (Dv * 0.2)) / Risk_Multiplier
        """
        if risk_multiplier < 1.0: 
            risk_multiplier = 1.0 # Cannot increase score due to low risk, only decrease
            
        base_score = (m_v * 0.4) + (e_v * 0.4) + (d_v * 0.2)
        final_score = base_score / risk_multiplier
        
        return round(max(0, min(100, final_score)), 1)
