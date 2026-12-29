"""Integration EXAMPLES: replace function bodies with your Day 6/7 components.
These examples intentionally return deterministic values; they are not an LLM.
Set FDE_RETRIEVER_ADAPTER=student_adapters:rank_policies
or FDE_AGENT_ADAPTER=student_adapters:classify_task, then restart the API.
"""
import re
def rank_policies(question,authorized_docs,k):
    tokens=set(re.findall(r"\w+",question.lower()))
    ranked=sorted(authorized_docs,key=lambda d:len(tokens & set(re.findall(r"\w+",d["text"].lower()))),reverse=True)
    return [d["id"] for d in ranked[:k] if len(tokens & set(re.findall(r"\w+",d["text"].lower())))>=2]

def classify_task(task,authorized_assets,allowed_intents):
    # Use your own agent's structured output to produce values in this exact contract.
    intent="VPN_ACCESS" if "vpn" in task.lower() else None
    asset=next((a["id"] for a in authorized_assets if a["id"].lower() in task.lower()),None)
    return {"intent":intent if intent in allowed_intents else None,"asset_id":asset}
