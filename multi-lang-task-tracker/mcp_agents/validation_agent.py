# mcp_agents/validation_agent.py
import subprocess, os

def run_pytest():
    try:
        out = subprocess.check_output(["pytest", "-q"], stderr=subprocess.STDOUT).decode()
        return True, out
    except subprocess.CalledProcessError as e:
        return False, e.output.decode()

def run_flake8():
    try:
        out = subprocess.check_output(["flake8"], stderr=subprocess.STDOUT).decode()
        return True, out
    except subprocess.CalledProcessError as e:
        # flake8 returns non-zero if issues found; capture output
        return False, e.output.decode()

def run_black_check():
    # run black --check
    try:
        subprocess.check_output(["black", "--check", "."], stderr=subprocess.STDOUT).decode()
        return True, "black OK"
    except subprocess.CalledProcessError as e:
        return False, e.output.decode()

def run_validation_suite():
    results = {}
    ok, out = run_pytest()
    results["pytest"] = {"ok": ok, "out": out}
    ok, out = run_flake8()
    results["flake8"] = {"ok": ok, "out": out}
    ok, out = run_black_check()
    results["black"] = {"ok": ok, "out": out}
    return results
