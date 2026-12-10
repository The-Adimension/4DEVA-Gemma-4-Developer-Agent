"""Code book for tool-call events: fixed rules that turn a call into structural codes. Nothing of the call's text is kept.

Used by call_events.py; documented in data/calls/CODEBOOK.md. Every function returns one value of a closed list.
"""
import builtins
import re

SETUP = {"swe_agent": "single agent", "swe_coder": "coder + analyzer", "code_analyzer": "coder + analyzer",
         "lane_a": "race lane", "lane_b": "race lane", "lane_c": "race lane",
         "worker_a": "race worker", "worker_b": "race worker", "worker_c": "race worker"}

STATUS = {"ok": "OK", "error:CommandError": "CMD_FAIL", "error:FileReadError": "READ_FAIL", "error:FileEditError": "EDIT_MISS",
          "error:FileWriteError": "WRITE_REFUSED", "rejected arguments": "ARG_REJECT", "error:BudgetExceeded": "BUDGET",
          "error:ValueError": "ARG_INVALID", "error:TimeoutExceeded": "TIMEOUT", "no result": "NONE"}

REPLY = {"tool_call": "CALL", "raw_tool_call_text": "RAW_CALL", "markers": "MARKERS", "loop": "LOOP", "no_tool_call": "NO_CALL"}

TOOL_GROUP = {"run_command": "shell", "read_file": "read", "edit_file": "edit", "write_file": "write", "submit_patch": "submit",
              "worker_a": "delegate", "worker_b": "delegate", "worker_c": "delegate", "code_analyzer": "delegate",
              "get_status": "status", "run_skill_script": "skill", "load_skill": "skill", "get_code_neighbors": "code_graph"}

BUILTIN_EXC = {n for n in dir(builtins) if n.endswith(("Error", "Exception")) or n in ("KeyboardInterrupt", "SystemExit", "StopIteration")}
PREFIX = re.compile(r"^\s*(?:cd\s+\S+\s*(?:&&|;)\s*|timeout\s+\d+\s+|[A-Z_]+=\S+\s+|export\s+[^;&]+(?:&&|;)\s*)+")


def cmd_class(command):
    """Class of a shell command from its leading words, after `cd X &&`, `timeout N` and variable settings."""
    c = PREFIX.sub("", command or "").strip()
    if not c:
        return "cd only" if (command or "").strip().startswith("cd") else "empty"
    if "<|" in c or c.startswith(("command:", "write_file(", "submit_patch")):
        return "call token in command"
    w = re.split(r"[\s;&|]+", c)[0].strip("\"'")
    if re.match(r"python3?$", w) and re.search(r"<<", c):
        return "python here-doc"
    if w == "pytest" or re.match(r"python3?\s+-m\s+pytest", c):
        return "run tests"
    if re.match(r"python3?$", w):
        return "run python"
    if w in ("grep", "find", "ls", "rg"):
        return "search"
    if w == "sed":
        return "edit by shell" if re.search(r"\s-i", c) else "view"
    if w in ("cat", "head", "tail", "wc", "nl"):
        return "edit by shell" if re.search(r"(?<![<>])>(?!&)", c) and w == "cat" else "view"
    if w in ("echo", "printf", "tee"):
        return "edit by shell" if ">" in c or w == "tee" else "print"
    if w == "git":
        return "git"
    if w in ("mkdir", "rm", "touch", "cp", "mv", "pwd"):
        return "file system"
    if w in ("pip", "pre-commit", "black", "isort"):
        return "install or format"
    if w == "if":
        return "shell logic"
    return "other"


def error_code(status_code, tool, message):
    """Reason code of a failed call from its error message, by fixed patterns; the message itself is not kept."""
    m = message or ""
    if status_code == "OK" or status_code == "NONE":
        return ""
    if status_code == "ARG_REJECT":
        return "missing required argument" if re.search(r"mandatory input parameters|is required", m) else "other rejection"
    if status_code == "ARG_INVALID":
        return "start line after end line" if "cannot be greater" in m else "invalid value"
    if status_code == "READ_FAIL":
        if re.search(r"Source path \S*[`*,]\S*start_line|[`*]\S*not found", m):
            return "arguments fused into path"
        return "path not found" if "not found" in m or "No such file" in m else "other read failure"
    if status_code == "WRITE_REFUSED":
        return "path outside workspace" if "escapes workspace" in m else "other write refusal"
    if status_code == "EDIT_MISS":
        if "identical" in m:
            return "old and new text identical"
        return "old text not found" if "not found" in m else "other edit failure"
    if status_code == "BUDGET":
        return "tool budget exhausted"
    if status_code == "TIMEOUT":
        return "time limit"
    if status_code == "CMD_FAIL":
        if "test session starts" in m:
            return "tests failed"
        if "Traceback (most recent call last)" in m:
            e = re.findall(r"^(\w+(?:Error|Exception))\b", m, re.M)
            return f"python {e[-1]}" if e and e[-1] in BUILTIN_EXC else "python other exception"
        if "unknown revision" in m or m.startswith("fatal:"):
            return "git error"
        if "invalid option" in m or "Usage:" in m:
            return "wrong command option"
        if "No such file" in m:
            return "path not found"
        if "command not found" in m:
            return "command not found"
        return "other command failure" if m else "non-zero exit, no message"
    return "other"


def ctx_bin(v):
    if v in ("", None):
        return ""
    for edge, name in ((4000, "<4k"), (6000, "4-6k"), (8000, "6-8k"), (10000, "8-10k"), (13000, "10-13k"), (17000, "13-17k"), (25000, "17-25k")):
        if v < edge:
            return name
    return "25k+"


def size_bin(v):
    for edge, name in ((100, "<100"), (250, "100-250"), (500, "250-500")):
        if v < edge:
            return name
    return "500+"


def pos_bin(share):
    return f"Q{min(5, int(float(share) * 5 - 1e-9) + 1)}"
