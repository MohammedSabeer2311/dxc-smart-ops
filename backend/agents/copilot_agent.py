import os
from openai import AzureOpenAI


def get_client():
    """
    Lazily create Azure OpenAI client.
    This prevents crashes during app import if env vars are missing.
    """
    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT")

    if not api_key or not endpoint or not deployment:
        raise RuntimeError(
            "Azure OpenAI is not configured. "
            "Please set AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, "
            "and AZURE_OPENAI_DEPLOYMENT."
        )

    return AzureOpenAI(
        api_key=api_key,
        azure_endpoint=endpoint,
        api_version="2024-02-15-preview"
    )


def run_ops_copilot(factory_data, factory_risk, it_ops_data, it_risk):
    client = get_client()

    prompt = f"""
You are a DXC Operations Copilot for Manufacturing.

You MUST analyze Factory Operations and IT Operations SEPARATELY.
Do NOT mix factory causes with IT causes.
Do NOT mix factory actions with IT actions.

====================
Factory Operations
====================
Factory Data:
{factory_data}

Factory Risk Analysis:
{factory_risk}

====================
IT Operations
====================
IT Ops Data:
{it_ops_data}

IT Ops Risk Analysis:
{it_risk}

====================
Tasks
====================

1. Identify FACTORY root cause (machines, lines, quality, maintenance only)
2. Identify FACTORY business impact
3. Recommend FACTORY next best action

4. Identify IT root cause (applications, infra, network, incidents only)
5. Identify IT business impact
6. Recommend IT next best action

7. Provide an OVERALL confidence level (High / Medium / Low)

====================
Response Format (STRICT JSON ONLY)
====================

{{
  "factory_ops": {{
    "root_cause": "",
    "business_impact": "",
    "recommended_action": ""
  }},
  "it_ops": {{
    "root_cause": "",
    "business_impact": "",
    "recommended_action": ""
  }},
  "overall_confidence": ""
}}

Rules:
- Do not include explanations outside JSON
- Do not mix factory and IT content
- Be concise and operational
"""

    response = client.chat.completions.create(
    model=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
    messages=[{"role": "user", "content": prompt}]
   )

    return response.choices[0].message.content
