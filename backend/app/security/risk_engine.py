SEVERITY_SCORE =  {
    "low" : 20,
    "medium" : 40,
    "high" : 70,
    "critical":90
}

def calculate_risk_score(matches):
    if not matches:
        return{
            "risk_score":0,
            "risk_level":"safe"
        }
    
    scores=[]

    for match in matches:
        severity=match.get("severity","low")
        score=SEVERITY_SCORE.get(severity,20)
        scores.append(score)

    risk_score=max(scores)

    if risk_score >=90:
        risk_level = "critical"
    elif risk_score >=70:
        risk_level = "high"
    elif risk_score >=40:
        risk_level = "medium"
    elif risk_score>=20:
        risk_level="low"
    else:
        risk_level="safe"

    return {
        "risk_score": risk_score,
        "risk_level": risk_level
    }