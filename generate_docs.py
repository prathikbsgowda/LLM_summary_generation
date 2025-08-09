# generate_docs.py
import os
from mcp_agents.orchestrator import run_pipeline

print("Running MCP orchestration (8 agent pipeline)...")
# Optionally load SLACK_WEBHOOK from env or config
slack = os.environ.get("SLACK_WEBHOOK") or ""
res = run_pipeline(notify_slack_url=slack)
print("Pipeline result:", res)
