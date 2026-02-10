
import os
import json
import requests
import streamlit as st
from typing import Any, Dict, Optional, Tuple

# =========================
# CONFIG
# =========================
DEFAULT_API_URL = os.getenv("OPS_API_URL", "http://127.0.0.1:8001/ops/analyze")

st.set_page_config(page_title="DXC Smart Ops Command Center", layout="wide")
st.title("🧠 DXC Smart Ops – Agentic Command Center")
st.caption("Multi‑Agent GenAI for Manufacturing & IT Operations")


# =========================
# SAFE JSON HELPERS
# =========================
def _strip_code_fences(s: str) -> str:
    """Remove ```json ... ``` or ``` ... ``` wrappers if present."""
    s = s.strip()
    if s.startswith("```"):
        # remove first line fence
        s = s.split("\n", 1)[-1]
        # remove trailing fence
        if s.endswith("```"):
            s = s[:-3]
    return s.strip()

def try_parse_json_string(val: Any) -> Any:
    """Parse JSON string if it looks like JSON; otherwise return as-is."""
    if not isinstance(val, str):
        return val

    s = _strip_code_fences(val).strip()

    # Sometimes JSON comes surrounded by quotes
    if len(s) >= 2 and ((s[0] == '"' and s[-1] == '"') or (s[0] == "'" and s[-1] == "'")):
        s = s[1:-1].strip()

    # Only attempt json parsing if it resembles JSON
    if (s.startswith("{") and s.endswith("}")) or (s.startswith("[") and s.endswith("]")):
        try:
            return json.loads(s)
        except Exception:
            return val

    return val

def deep_parse(obj: Any, depth: int = 0, max_depth: int = 6) -> Any:
    """Recursively parse JSON-like strings into dict/list safely (no infinite recursion)."""
    if depth >= max_depth:
        return obj

    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if isinstance(v, str):
                pv = try_parse_json_string(v)
                out[k] = deep_parse(pv, depth + 1, max_depth)
            else:
                out[k] = deep_parse(v, depth + 1, max_depth)
        return out

    if isinstance(obj, list):
        return [deep_parse(try_parse_json_string(x) if isinstance(x, str) else x, depth + 1, max_depth) for x in obj]

    if isinstance(obj, str):
        parsed = try_parse_json_string(obj)
        # stop if no change
        if parsed == obj:
            return obj
        return deep_parse(parsed, depth + 1, max_depth)

    return obj

def ensure_dict(val: Any) -> Dict[str, Any]:
    """
    Guarantee a dict return:
      - if val is dict -> return val
      - if val is JSON string -> parse -> dict
      - else -> {}
    """
    if isinstance(val, dict):
        return val
    if isinstance(val, str):
        parsed = deep_parse(val, max_depth=3)
        if isinstance(parsed, dict):
            return parsed
    return {}

def as_text(v: Any) -> str:
    if v is None or v == "":
        return "N/A"
    if isinstance(v, (dict, list)):
        return json.dumps(v, indent=2)
    return str(v)


# =========================
# API CALL (GET/POST/AUTO)
# =========================
def call_api(url: str, method: str, payload: Optional[Dict[str, Any]], timeout: int) -> Tuple[int, str, Dict[str, Any], str]:
    headers = {"Content-Type": "application/json"}

    def to_json(resp: requests.Response) -> Dict[str, Any]:
        try:
            return resp.json()
        except Exception:
            return {}

    try:
        if method == "GET":
            r = requests.get(url, headers=headers, timeout=timeout)
            return r.status_code, r.text, to_json(r), "GET"

        if method == "POST":
            r = requests.post(url, json=payload or {}, headers=headers, timeout=timeout)
            return r.status_code, r.text, to_json(r), "POST"

        # AUTO: try GET first
        r = requests.get(url, headers=headers, timeout=timeout)
        if r.status_code == 405:
            r2 = requests.post(url, json=payload or {}, headers=headers, timeout=timeout)
            return r2.status_code, r2.text, to_json(r2), "POST (fallback)"
        return r.status_code, r.text, to_json(r), "GET (auto)"

    except requests.exceptions.RequestException as e:
        return 0, f"Request failed: {e}", {}, "NONE"


# =========================
# SIDEBAR
# =========================
with st.sidebar:
    st.header("⚙️ Settings")
    api_url = st.text_input("Backend API URL", value=DEFAULT_API_URL)
    method = st.selectbox("HTTP Method", ["AUTO", "GET", "POST"], index=0)
    timeout = st.slider("Timeout (seconds)", 10, 300, 90)

    st.subheader("📦 Optional Payload (only if backend needs it)")
    send_payload = st.checkbox("Send JSON payload", value=False)

    show_debug = st.checkbox("Show Debug Panel", value=True)
    show_parsed = st.checkbox("Show Parsed Payload", value=False)

payload = None
if send_payload:
    payload = {"plant_id": plant_id, "production_line": production_line, "shift": shift}

if "state" not in st.session_state:
    st.session_state.state = None


# =========================
# RUN ANALYSIS
# =========================
if st.button("🚀 Run Ops Analysis"):
    with st.spinner("Agents are analyzing operations..."):
        status, raw_text, resp_json, method_used = call_api(api_url, method, payload, timeout)

    if show_debug:
        with st.expander("🛠 Debug (Raw Backend Response)", expanded=True):
            st.write("**API URL:**", api_url)
            st.write("**Method Used:**", method_used)
            st.write("**HTTP Status:**", status)
            st.code(raw_text if raw_text else "<empty>", language="json")

    if status == 0:
        st.error("❌ Cannot reach backend. Start uvicorn and confirm the port.")
        st.stop()

    if status >= 400:
        st.error(f"❌ Backend returned error {status}. Check Debug panel above.")
        st.stop()

    parsed = deep_parse(resp_json, max_depth=6)

    # ✅ Your backend may return the insights under dxc_ops_copilot OR dx_ops_copilot
    # But that value may sometimes be dict, sometimes JSON string, sometimes plain text.
    copilot_raw = parsed.get("dxc_ops_copilot") or parsed.get("dx_ops_copilot")

    copilot = ensure_dict(deep_parse(copilot_raw, max_depth=6))  # always dict or {}

    st.session_state.state = {
        "raw": parsed,
        "copilot_raw": copilot_raw,
        "copilot": copilot
    }
    st.success("✅ Analysis completed")


# =========================
# RENDER RESULTS
# =========================
state = st.session_state.state
if not state:
    st.info("Click **Run Ops Analysis** to start the agentic workflow.")
    st.stop()

raw = state["raw"]
copilot_raw = state["copilot_raw"]
copilot = state["copilot"]

if show_parsed:
    with st.expander("🔎 Parsed Payload (after deep parsing)", expanded=False):
        st.json(raw)

# If copilot is empty dict, show warning & show what we received
if not copilot:
    st.warning(
        "⚠️ Copilot insights were not returned as JSON this time (or missing). "
        "Showing telemetry only. Check Debug panel and copilot_raw below."
    )
    with st.expander("🧾 copilot_raw (what backend sent)", expanded=True):
        st.write(copilot_raw)

# Telemetry sections
factory_telemetry = raw.get("factory_ops", {}) if isinstance(raw.get("factory_ops"), dict) else {}
it_telemetry = raw.get("it_ops", {}) if isinstance(raw.get("it_ops"), dict) else {}

factory_risk = raw.get("factory_risk_analysis", {}) if isinstance(raw.get("factory_risk_analysis"), dict) else {}
it_risk = raw.get("it_ops_risk_analysis", {}) if isinstance(raw.get("it_ops_risk_analysis"), dict) else {}

# Insights sections (safe even if copilot empty dict)
factory_insights = copilot.get("factory_ops", {}) if isinstance(copilot.get("factory_ops"), dict) else {}
it_insights = copilot.get("it_ops", {}) if isinstance(copilot.get("it_ops"), dict) else {}
confidence = copilot.get("overall_confidence", "N/A")

# Timeline
st.subheader("🕒 Agentic Decision Timeline")
timeline = [
    ("🟢", "Anomaly Detected", "Factory telemetry & IT signals captured"),
    ("🟡", "Factory Risk Agent", f"Risk: {factory_risk.get('factory_risk_level', 'N/A')}"),
    ("🟠", "IT Ops Risk Agent", f"Risk: {it_risk.get('it_ops_risk_level', 'N/A')}"),
    ("🔵", "DXC Ops Copilot", "Cross-domain reasoning & recommendations"),
    ("🟣", "Ops Manager", f"Confidence: {confidence}"),
]
for icon, title, desc in timeline:
    st.markdown(f"**{icon} {title}** — {desc}")

st.divider()

# Cards
col1, col2 = st.columns(2)

with col1:
    st.subheader("🏭 Factory Operations (Insights)")
    st.markdown(f"**Root Cause**  \n{as_text(factory_insights.get('root_cause'))}")
    st.markdown(f"**Business Impact**  \n{as_text(factory_insights.get('business_impact'))}")
    st.markdown(f"**Recommended Action**  \n{as_text(factory_insights.get('recommended_action'))}")

    with st.expander("📟 Factory Telemetry (Click this For more details)", expanded=False):
        st.json(factory_telemetry)

    with st.expander("⚠️ Factory Risk Analysis (Click this For more details)", expanded=False):
        st.json(factory_risk)

with col2:
    st.subheader("🖥️ IT Operations (Insights)")
    st.markdown(f"**Root Cause**  \n{as_text(it_insights.get('root_cause'))}")
    st.markdown(f"**Business Impact**  \n{as_text(it_insights.get('business_impact'))}")
    st.markdown(f"**Recommended Action**  \n{as_text(it_insights.get('recommended_action'))}")

    with st.expander("📟 IT Telemetry (Click this For more details)", expanded=False):
        st.json(it_telemetry)

    with st.expander("⚠️ IT Risk Analysis (Click this For more details)", expanded=False):
        st.json(it_risk)

st.divider()

# Executive Summary
st.subheader("📊 Executive Summary")
c1, c2, c3 = st.columns(3)
c1.metric("Confidence Level", str(confidence))
c2.metric("Estimated Downtime Avoided", "2.5 hrs")
c3.metric("Cost Avoidance", "$120K")

st.caption("Human‑in‑the‑loop approval simulated for demo purposes")
