#!/usr/bin/env python3
"""Compare the tables and examples of the pages with the source. Standard library only."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
MESSAGES = (ROOT / "docs" / "bus-messages.md").read_text(encoding="utf-8")
TOOLBOXES = (ROOT / "docs" / "toolboxes.md").read_text(encoding="utf-8")
SOURCE = ast.parse((ROOT / "ovos_phal_plugin_tools" / "__init__.py").read_text(encoding="utf-8"))
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

failures = []


def compare(label, documented, actual):
    print(f"{label}: {documented}")
    if documented != actual:
        failures.append(f"{label}: page has {documented}, source has {actual}")


def section(text, heading):
    return text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]


def rows(text, header):
    """First-column names of the table whose first header cell is `header`."""
    match = re.search(rf"^\| {header} \|.*\n\|.*\n((?:\|.*\n?)+)", text, re.M)
    if not match:
        return set()
    return {line.split("|")[1].strip().strip("`") for line in match[1].splitlines()}


def blocks(text, language):
    return re.findall(rf"```{language}\n(.*?)```", text, re.S)


functions = {n.name: n for n in ast.walk(SOURCE) if isinstance(n, ast.FunctionDef)}
calls = [n for n in ast.walk(SOURCE) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
topics = {c.args[0].value: c.args[1].attr for c in calls
          if c.func.attr == "on" and ast.unparse(c.func.value) == "self.bus"}

compare("topics in README.md", rows(section(README, "Bus API reference"), "Message"), set(topics))
compare("topics in bus-messages.md", set(re.findall(r"^## `(ovos\.tools\.\w+)`", MESSAGES, re.M)), set(topics))

for topic, handler in topics.items():
    nodes = list(ast.walk(functions[handler]))
    replies = {k.value for n in nodes if isinstance(n, ast.Dict) for k in n.keys if k}
    if topic == "ovos.tools.list":
        replies -= {"toolbox_id"}
    requests = {n.args[0].value for n in nodes
                if isinstance(n, ast.Call) and ast.unparse(n.func) == "message.data.get"}
    body = section(MESSAGES, f"`{topic}`")
    compare(f"{topic} reply fields", rows(body, "Reply field"), replies)
    compare(f"{topic} request fields", rows(body, "Request field"), requests)
    cell = re.search(rf"^\| `{re.escape(topic)}` \|([^|]*)\|", README, re.M)[1]
    compare(f"{topic} request data in README.md", set(re.findall(r"`(\w+)`", cell)), requests)
    if topic == "ovos.tools.get":
        # a list entry has the keys of a `get` reply
        entry = section(MESSAGES, "`ovos.tools.list`")
        compare("ovos.tools.list entry keys", set(re.findall(r"^- `(\w+)`:", entry, re.M)), replies - {"error"})

strings = [ast.unparse(n)[2:-1] if isinstance(n, ast.JoinedStr) else n.value
           for n in ast.walk(SOURCE)
           if isinstance(n, ast.JoinedStr) or (isinstance(n, ast.Constant) and isinstance(n.value, str))]
for message in ("Missing required field: 'name'", "Unknown tool: '<name>'"):
    compare(f"error {message!r}", message in MESSAGES, message.replace("<name>", "{name}") in strings)

(entry_point,) = PROJECT["entry-points"]["opm.phal"]
config = json.loads(blocks(README, "json")[0])["PHAL"]
compare("config section", set(config), {entry_point})
compare("config keys", rows(section(README, "Configuration"), "Key"), {"enabled", "<toolbox entry point name>"})
compare("toolbox config default", "| `{}` |" in README, "self.config.get(ep_name, {})" in ast.unparse(SOURCE))

toolbox_project = tomllib.loads(blocks(TOOLBOXES, "toml")[0])["project"]
(toolbox_name,) = toolbox_project["entry-points"]["opm.agents.toolbox"]
example = ast.parse(blocks(TOOLBOXES, "python")[0])
keywords = [k for n in ast.walk(example) if isinstance(n, ast.Call) for k in n.keywords]
compare("example toolbox_id", [k.value.value for k in keywords if k.arg == "toolbox_id"], [toolbox_name])
init = next(n for n in ast.walk(example) if isinstance(n, ast.FunctionDef) and n.name == "__init__")
created = next(n for n in ast.walk(functions["_load_toolboxes"])
               if isinstance(n, ast.Call) and ast.unparse(n.func) == "cls")
compare("example __init__ arguments", {a.arg for a in init.args.args[1:]}, {k.arg for k in created.keywords})
compare("example config key", toolbox_name in config["ovos-phal-plugin-tools"], True)
tools = [k.value.value for k in keywords if k.arg == "name"]
invoke = re.search(r'"ovos\.tools\.invoke", \{"name": "(\w+)"', blocks(README, "python")[0])
compare("tool that the README example calls", [invoke[1]], tools)

# the example `add` tool returns the sum of its arguments
args = json.loads(re.search(r'"args": (\{[^}]*\})', blocks(README, "python")[0])[1])
(output,) = [n for n in example.body if isinstance(n, ast.ClassDef) and n.name == "AddOutput"]
added = {"name": invoke[1], "result": {output.body[0].target.id: sum(args.values())}}
success, unknown = [json.loads(b) for b in blocks(MESSAGES, "json")]
compare("reply in README.md", ast.literal_eval(blocks(README, "text")[0]), added)
compare("reply in bus-messages.md", success, added)
compare("unknown tool reply", unknown,
        {"name": unknown["name"], "error": f"Unknown tool: '{unknown['name']}'"})

for failure in failures:
    print("FAIL", failure)
print(f"failures: {len(failures)}")
sys.exit(1 if failures else 0)
