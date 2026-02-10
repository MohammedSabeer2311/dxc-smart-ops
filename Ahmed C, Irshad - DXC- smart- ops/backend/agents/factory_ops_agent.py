def analyze_factory_risk(factory):
    risk_score = 0
    reasons = []

    if factory["machine_status"] in ["Down", "Degraded"]:
        risk_score += 40
        reasons.append("Machine not in healthy state")

    if factory["temperature_celsius"] > 85:
        risk_score += 20
        reasons.append("High machine temperature")

    if factory["vibration_mm_s"] > 7:
        risk_score += 15
        reasons.append("Abnormal vibration detected")

    if factory["defect_rate_percent"] > 5:
        risk_score += 15
        reasons.append("High defect rate")

    if factory["maintenance_status"] == "Immediate":
        risk_score += 20
        reasons.append("Immediate maintenance required")

    return {
        "factory_risk_score": min(risk_score, 100),
        "factory_risk_level": "High" if risk_score >= 60 else "Medium",
        "factory_risk_reasons": reasons
    }
