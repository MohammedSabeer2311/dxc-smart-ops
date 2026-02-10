from fastapi import FastAPI
from orchestrator import run_ops_flow

app = FastAPI(title="DXC Smart Operations")

@app.get("/ops/analyze")
def analyze():
    return run_ops_flow()
