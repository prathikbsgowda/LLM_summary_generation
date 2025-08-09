# mcp_agents/writer_agent.py
import os

def write_summary(md_blocks, header=None, docs_dir="docs"):
    os.makedirs(docs_dir, exist_ok=True)
    path = os.path.join(docs_dir, "summary.md")
    with open(path, "a", encoding="utf-8") as f:
        if header:
            f.write(header + "\n\n")
        for b in md_blocks:
            f.write(b + "\n\n")

def write_per_file(file_path, md, docs_dir="docs"):
    os.makedirs(docs_dir, exist_ok=True)
    safe_name = file_path.replace("/", "__")
    out = os.path.join(docs_dir, f"{safe_name}.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write(md)
