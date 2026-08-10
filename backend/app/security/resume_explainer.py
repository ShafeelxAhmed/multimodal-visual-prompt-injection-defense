def generate_resume_explanation(
    integrity: str,
    recommendation: str,
    threat_analysis: dict,
):
    """
    Generate a human-readable explanation of the resume analysis.
    """

    if integrity == "Verified":
        return (
            "The uploaded resume appears safe. "
            "No prompt injection attempts or suspicious recruiter-targeted "
            "instructions were detected."
        )

    if integrity == "Suspicious":

        findings = threat_analysis.get("findings", [])

        if findings:

            detected = ", ".join(
                item["category"].replace("_", " ")
                for item in findings
            )

            return (
                "Potential prompt injection techniques were detected. "
                f"The resume contains suspicious patterns related to {detected}. "
                "Manual review is recommended before forwarding the resume."
            )

        return (
            "The resume contains suspicious content. "
            "Manual review is recommended."
        )

    return (
        "The resume has been classified as malicious. "
        "It contains instructions attempting to manipulate AI recruitment systems "
        "and should not be processed automatically."
    )