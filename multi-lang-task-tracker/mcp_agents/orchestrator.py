# mcp_agents/orchestrator.py
import subprocess, os, json
from datetime import datetime
from mcp_agents.agents import detect_lang, parse_file
from mcp_agents.llm_agent import generate_with_llm
from mcp_agents.dependency_agent import analyze_file_deps, analyze_repo_packages
from mcp_agents.writer_agent import write_summary, write_per_file
from mcp_agents.validation_agent import run_validation_suite
from mcp_agents.notify_agent import post_slack

CACHE_FILE = ".doc_cache"

def git_has_commit_before_head():
    try:
        subprocess.check_output(["git", "rev-parse", "--verify", "HEAD~1"], stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False

def get_changed_files():
    try:
        if git_has_commit_before_head():
            out = subprocess.check_output(["git", "diff", "--name-only", "HEAD~1", "HEAD"]).decode().splitlines()
        else:
            out = subprocess.check_output(["git", "ls-files"]).decode().splitlines()
    except Exception:
        out = []
    return [f for f in out if f and os.path.exists(f)]

def load_cache():
    if os.path.exists(CACHE_FILE):
        try:
            return json.load(open(CACHE_FILE))
        except:
            return {}
    return {}

def save_cache(c):
    with open(CACHE_FILE, "w") as f:
        json.dump(c, f, indent=2)

def file_hash(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()

def run_pipeline(notify_slack_url=None):
    changed = get_changed_files()
    if not changed:
        print("No changed files.")
        return {"status": "no_changes"}
    cache = load_cache()
    md_blocks = []
    per_file_written = []
    for path in changed:
        lang = detect_lang(path)
        parsed = parse_file(path, lang)
        h = file_hash(path)
        if cache.get(path) == h:
            print(f"Skipping {path} (unchanged since last doc).")
            continue
        # 4. Doc generation (LLM)
        doc_md = generate_with_llm(path, parsed, lang)
        # 5. Dependency analysis
        deps = analyze_file_deps(parsed, path)
        repo_pkgs = analyze_repo_packages(os.getcwd())
        # Prepare markdown block
        header = f"## {path}\n**Language:** {lang}\n**Detected imports:** {deps}\n\n"
        md = header + doc_md + "\n\n**Repo packages:**\n" + str(repo_pkgs)
        md_blocks.append(md)
        write_per_file(path, md)
        per_file_written.append(path)
        cache[path] = h
    if md_blocks:
        header = f"---\nGenerated: {datetime.utcnow().isoformat()} UTC\n---"
        write_summary(md_blocks, header=header)
        save_cache(cache)

    # 7. Validation
    val_results = run_validation_suite()
    # 8. Notification
    notify_text = f"Docs generated for files: {per_file_written}\nValidation: { {k:v['ok'] for k,v in val_results.items()} }"
    if notify_slack_url:
        ok, resp = post_slack(notify_slack_url, notify_text)
        print("Slack notify:", ok, resp)
    return {"status": "ok", "files": per_file_written, "validation": val_results}
