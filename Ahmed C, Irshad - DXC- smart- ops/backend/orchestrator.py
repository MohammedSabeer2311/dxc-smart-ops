from data_generator import generate_factory_data, generate_it_ops_data
from agents.factory_ops_agent import analyze_factory_risk
from agents.it_ops_agent import analyze_it_ops_risk

from agents.copilot_agent import run_ops_copilot

def run_ops_flow():
    factory_data = generate_factory_data()
    it_ops_data = generate_it_ops_data()

    factory_risk = analyze_factory_risk(factory_data)
    it_ops_risk = analyze_it_ops_risk(it_ops_data)

    copilot_response = run_ops_copilot(
        factory_data,
        factory_risk,
        it_ops_data,
        it_ops_risk
    )

    return {
        "factory_ops": factory_data,
        "factory_risk_analysis": factory_risk,
        "it_ops": it_ops_data,
        "it_ops_risk_analysis": it_ops_risk,
        "dxc_ops_copilot": copilot_response
    }
