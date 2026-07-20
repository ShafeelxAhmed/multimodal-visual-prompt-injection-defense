import json
from pathlib import Path

RULES_DIR=Path(__file__).parent

def load_rules():
    rules = []
    for rule in RULES_DIR.glob("*.json"):
        with open(rule, "r", encoding="utf-8") as file:
            rule=json.load(file)
            if rule:
                rules.append(rule)
    return rules