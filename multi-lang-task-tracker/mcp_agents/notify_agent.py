# mcp_agents/notify_agent.py
import os, requests, json

def post_slack(webhook_url, text):
    if not webhook_url:
        return False, "No webhook provided"
    payload = {"text": text}
    try:
        r = requests.post(webhook_url, json=payload, timeout=10)
        return r.ok, r.text
    except Exception as e:
        return False, str(e)

def post_github_pr_comment(repo_full_name, pr_number, body, gh_token):
    # requires GITHUB_TOKEN with repo scope
    if not gh_token:
        return False, "No token"
    url = f"https://api.github.com/repos/{repo_full_name}/issues/{pr_number}/comments"
    headers = {"Authorization": f"token {gh_token}", "Accept": "application/vnd.github.v3+json"}
    data = {"body": body}
    try:
        r = requests.post(url, headers=headers, json=data, timeout=10)
        return r.ok, r.text
    except Exception as e:
        return False, str(e)
