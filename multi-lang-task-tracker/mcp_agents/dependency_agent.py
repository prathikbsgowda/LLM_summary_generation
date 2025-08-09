# mcp_agents/dependency_agent.py
import os, json

def analyze_file_deps(parsed, filepath):
    deps = set(parsed.get("imports", []))
    # For python relative imports like .utils, try to normalize
    normalized = set()
    for d in deps:
        if d.startswith("."):
            normalized.add(d.lstrip("."))
        else:
            normalized.add(d)
    return list(normalized)

def analyze_repo_packages(repo_root="."):
    results = {"python_requirements": [], "node_dependencies": []}
    req = os.path.join(repo_root, "requirements.txt")
    if os.path.exists(req):
        try:
            with open(req) as f:
                results["python_requirements"] = [line.strip() for line in f if line.strip() and not line.startswith("#")]
        except Exception:
            pass
    pkg = os.path.join(repo_root, "package.json")
    if os.path.exists(pkg):
        try:
            j = json.load(open(pkg))
            deps = j.get("dependencies", {})
            results["node_dependencies"] = list(deps.keys())
        except Exception:
            pass
    return results
