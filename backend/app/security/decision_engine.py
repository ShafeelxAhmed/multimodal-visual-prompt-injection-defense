def make_decision(risk_score: int):
    if risk_score>=70:
        return{
            "action":"block",
            "reason":"High-risk prompt injection pattern detected."
        }
    if risk_score>=40:
        return {
            "action":"review",
            "reason":"Medium-risk suspicious instruction detected"
        }
    
    return {
        "action":"allow",
        "reason":"No significant prompt injection risk detected."
    }