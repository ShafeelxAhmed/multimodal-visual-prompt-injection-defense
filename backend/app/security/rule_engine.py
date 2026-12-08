from app.security.rules.rule_loader import load_rules

def scan_text(text: str):
    rules = load_rules()
    matches=[]

    normalized_text = text.lower()
    
    for rule in rules:
        patterns=rule.get("patterns",[])
        for pattern in patterns:
            normalized_pattern=pattern.lower()
            
            if normalized_pattern in normalized_text:
                matches.append({
                    "rule_id": rule.get("id"),
                    "rule_name": rule.get("name"),
                    "description": rule.get("description"),
                    "severity":rule.get("severity"),
                    "matched_pattern": pattern
                }) 

    return matches