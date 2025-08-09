# mcp_agents/agents.py
import os, re, ast

def detect_lang(filepath):
    ext = os.path.splitext(filepath)[1].lower()
    mapping = {
        ".js": "JavaScript", ".jsx": "JavaScript", ".ts": "TypeScript",
        ".py": "Python", ".sql": "SQL", ".sh": "Bash",
        ".yaml": "YAML", ".yml": "YAML", ".json": "JSON", ".html": "HTML"
    }
    return mapping.get(ext, "Unknown")

# ----- Parsers -----
def extract_python_functions_and_imports(code):
    funcs = []
    imports = []
    try:
        tree = ast.parse(code)
        for node in tree.body:
            if isinstance(node, ast.FunctionDef):
                funcs.append(node.name)
            elif isinstance(node, ast.Import):
                for n in node.names:
                    imports.append(n.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                imports.append(module)
    except Exception:
        pass
    return funcs, list(set(imports))

def extract_js_functions_and_imports(code):
    funcs = re.findall(r'function\s+([A-Za-z0-9_]+)\s*\(', code)
    funcs += re.findall(r'const\s+([A-Za-z0-9_]+)\s*=\s*\(', code)
    imports = re.findall(r'import\s+.*\s+from\s+[\'"]([^\'"]+)[\'"]', code)
    return list(set(funcs)), list(set(imports))

def parse_file(filepath, lang):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            code = f.read()
    except Exception:
        code = ""
    if lang == "Python":
        funcs, imports = extract_python_functions_and_imports(code)
    elif lang in ("JavaScript", "TypeScript"):
        funcs, imports = extract_js_functions_and_imports(code)
    else:
        funcs, imports = [], []
    return {"content": code, "functions": funcs, "imports": imports}
