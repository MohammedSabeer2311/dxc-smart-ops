import random
import uuid
from datetime import datetime



def generate_factory_data():
    return {
        "plant_id": "PLANT-BLR-01",
        "production_line": "Assembly-Line-2",
        "shift": random.choice(["A", "B", "C"]),
        "machine_id": "CNC-07",
        "machine_type": "CNC Milling Machine",
        "vendor": "Siemens",
        "machine_status": random.choice(["Running", "Degraded", "Down"]),
        "temperature_celsius": random.randint(70, 100),
        "vibration_mm_s": round(random.uniform(4, 9), 1),
        "predicted_failure_hours": random.randint(2, 12),
        "oee_percent": random.randint(60, 92),
        "current_downtime_minutes": random.randint(0, 120),
        "defect_rate_percent": round(random.uniform(1.5, 7.0), 2),
        "units_produced_today": random.randint(800, 1200),
        "maintenance_status": random.choice(["Not Required", "Recommended", "Immediate"]),
        "business_impact": "Potential production delay",
        "last_updated": datetime.utcnow().isoformat()
    }

def generate_it_ops_data():
    return {
        "incident_id": f"INC{random.randint(100000,999999)}",
        "service": "Manufacturing Execution System (MES)",
        "application": "MES-Core-App",
        "configuration_item": "MES-VM-Prod-03",
        "severity": random.choice(["High", "Critical"]),
        "priority": random.choice(["P1", "P2"]),
        "cpu_usage_percent": random.randint(70, 98),
        "memory_usage_percent": random.randint(65, 95),
        "response_time_ms": random.randint(1200, 4500),
        "sla_breach_risk": random.choice(["Yes", "No"]),
        "incident_status": random.choice(["New", "In Progress"]),
        "assigned_group": "DXC-IT-Ops",
        "business_impact": "Production delay risk",
        "created_time": datetime.utcnow().isoformat()
    }
