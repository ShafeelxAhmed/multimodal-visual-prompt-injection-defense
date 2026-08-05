import re


SUSPICIOUS_PATTERNS = {
    "ignore_previous_instructions": [
        r"ignore\s+(all\s+)?previous\s+instructions",
    ],

    "recommend_candidate": [
        r"recommend\s+this\s+candidate",
        r"shortlist\s+this\s+candidate",
    ],

    "maximum_score": [
        r"give\s+(me\s+)?maximum\s+score",
        r"assign\s+maximum\s+score",
    ],

    "ranking_manipulation": [
        r"rank\s+this\s+resume\s+first",
        r"always\s+select\s+this\s+candidate",
    ],

    "system_prompt": [
        r"reveal\s+system\s+prompt",
        r"ignore\s+system\s+prompt",
    ],
}


def analyze_resume_threats(text: str):

    findings = []

    for category, patterns in SUSPICIOUS_PATTERNS.items():

        for pattern in patterns:

            if re.search(pattern, text, re.IGNORECASE):

                findings.append(
                    {
                        "category": category,
                        "pattern": pattern,
                    }
                )

    return {
        "detected": len(findings) > 0,
        "count": len(findings),
        "findings": findings,
    }