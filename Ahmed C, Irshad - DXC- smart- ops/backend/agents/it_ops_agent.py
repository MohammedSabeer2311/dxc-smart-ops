def analyze_it_ops_risk(it_ops):
    risk_score = 0
    reasons = []

    if it_ops["severity"] == "Critical":
        risk_score += 30
        reasons.append("Critical incident")

    if it_ops["cpu_usage_percent"] > 85:
        risk_score += 20
        reasons.append("High CPU utilization")

    if it_ops["memory_usage_percent"] > 85:
        risk_score += 15
        reasons.append("High memory utilization")

    if it_ops["response_time_ms"] > 3000:
        risk_score += 15
        reasons.append("High application latency")

    if it_ops["sla_breach_risk"] == "Yes":
        risk_score += 30
        reasons.append("SLA breach risk")

    return {
        "it_ops_risk_score": min(risk_score, 100),
        "it_ops_risk_level": "High" if risk_score >= 60 else "Medium",
        "it_ops_risk_reasons": reasons
    }
