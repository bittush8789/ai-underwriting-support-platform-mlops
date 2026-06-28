class DecisionEngine:
    @staticmethod
    def evaluate_decision(risk_score: int, fraud_score: int) -> str:
        """
        Applies underwriting business rules to yield final decision recommendation:
        - IF Fraud Score > 70 THEN REJECT
        - IF Risk Score > 80 THEN MANUAL REVIEW
        - IF Risk Score < 40 AND Fraud Score < 20 THEN APPROVE
        - Else default to MANUAL_REVIEW
        """
        if fraud_score > 70:
            return "REJECT"
        elif risk_score > 80:
            return "MANUAL_REVIEW"
        elif risk_score < 40 and fraud_score < 20:
            return "APPROVE"
        else:
            return "MANUAL_REVIEW"
