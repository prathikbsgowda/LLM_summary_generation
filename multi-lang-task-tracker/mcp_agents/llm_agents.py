# mcp_agents/llm_agent.py
import os, textwrap

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")

# Try to import backends
_llama_available = False
_gpt4all_available = False
try:
    from llama_cpp import Llama
    _llama_available = True
except Exception:
    _llama_available = False
try:
    from gpt4all import GPT4All
    _gpt4all_available = True
except Exception:
    _gpt4all_available = False

SYSTEM_PROMPT = textwrap.dedent("""
You are a documentation generator. Given file path, language, functions and a code preview,
produce a Markdown block with:
- A 2-4 sentence summary of file purpose
- A 'Functions' section with suggested one-line docstrings for each function
- A short 'Notes' section for dependencies or TODOs
Respond in Markdown only.
""").strip()

def simple_fallback(parsed, lang):
    funcs = parsed.get("functions", [])
    if funcs:
        return f"**Detected functions:** {funcs}\n\n_Add docstrings describing purpose, params, returns._"
    return parsed.get("content", "")[:800]

def build_prompt(path, parsed, lang):
    preview = parsed.get("content", "")
    funcs = parsed.get("functions", [])
    prompt = SYSTEM_PROMPT + f"\n\nFile: {path}\nLanguage: {lang}\n\n"
    if funcs:
        prompt += "Functions:\n"
        for f in funcs:
            prompt += f"- {f}\n"
    prompt += "\nContent preview:\n"
    prompt += (preview[:2000] + "...") if len(preview) > 2000 else preview
    prompt += "\n\nGenerate Markdown now."
    return prompt

def _call_llama(model_path, prompt, max_tokens=512, temp=0.1):
    llm = Llama(model_path=model_path, n_threads=max(1, min(4, os.cpu_count() or 1)))
    out = llm(prompt=prompt, max_tokens=max_tokens, temperature=temp)
    if isinstance(out, dict):
        c = out.get("choices", [{}])[0]
        return (c.get("text") or c.get("message", {}).get("content") or "").strip()
    return str(out)

def _call_gpt4all(model_path, prompt, max_tokens=512, temp=0.1):
    gpt = GPT4All(model_path)
    out = gpt.generate(prompt, max_length=max_tokens)
    return out

def generate_with_llm(path, parsed, lang):
    prompt = build_prompt(path, parsed, lang)
    # Try llama
    if _llama_available and os.path.isdir(MODEL_DIR):
        for fname in os.listdir(MODEL_DIR):
            if fname.endswith((".gguf", ".ggml", ".bin")):
                model = os.path.join(MODEL_DIR, fname)
                try:
                    return _call_llama(model, prompt)
                except Exception as e:
                    print("[llm_agent] llama failed:", e)
    # Try gpt4all
    if _gpt4all_available and os.path.isdir(MODEL_DIR):
        for fname in os.listdir(MODEL_DIR):
            if fname.endswith(".bin"):
                try:
                    return _call_gpt4all(os.path.join(MODEL_DIR, fname), prompt)
                except Exception as e:
                    print("[llm_agent] gpt4all failed:", e)
    # Fallback
    return simple_fallback(parsed, lang)
