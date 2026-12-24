# Toolboxes

<!-- agent-hint
covers: how to write a toolbox, and how the plugin loads, configures and reloads toolboxes
source: ovos_phal_plugin_tools/__init__.py, test/test_unit.py
generated: no
verify: python3 docs/check_examples.py
see: docs/bus-messages.md
-->

Use this page to write a tool plugin that this PHAL plugin can load.

## Write a toolbox

Register the class in the `opm.agents.toolbox` entry point group of your package:

```toml
[project]
name = "my-math-tools"
version = "0.1.0"
dependencies = ["ovos-plugin-manager>=2.11.1a1"]

[project.entry-points."opm.agents.toolbox"]
my-math-tools = "my_math_tools:MathToolBox"
```

Write the class in `my_math_tools/__init__.py`:

```python
from typing import List

from ovos_plugin_manager.templates.agent_tools import AgentTool, ToolArguments, ToolBox, ToolOutput
from pydantic import Field


class AddArgs(ToolArguments):
    a: int = Field(..., description="First operand")
    b: int = Field(..., description="Second operand")


class AddOutput(ToolOutput):
    result: int = Field(..., description="Sum")


class MathToolBox(ToolBox):
    def __init__(self, config=None, bus=None):
        super().__init__(toolbox_id="my-math-tools", config=config, bus=bus)

    def discover_tools(self) -> List[AgentTool]:
        return [
            AgentTool(
                name="add",
                description="Add two integers.",
                argument_schema=AddArgs,
                output_schema=AddOutput,
                tool_call=lambda args: AddOutput(result=args.a + args.b),
            )
        ]
```

The plugin creates each toolbox with the arguments `config` and `bus` only. Your `__init__` must accept these two, and it must give `toolbox_id` to the base class. Use the entry point name as the `toolbox_id`.

Install the package in the environment of the PHAL service, then restart the service.

## How the plugin loads toolboxes

At start, the plugin finds all installed `opm.agents.toolbox` entry points and creates one object of each. The log of the PHAL service shows the result:

```text
[ovos-phal-plugin-tools] found <count> toolbox plugin(s): <entry point names>
```

The configuration of a toolbox is the block with its entry point name, in `PHAL.ovos-phal-plugin-tools`. A toolbox with no block gets `{}`.

| Condition | Result |
| :--- | :--- |
| The toolbox raises an exception in `__init__`. | The plugin logs `failed to load toolbox` and continues with the other toolboxes. |
| `discover_tools()` raises an exception while the object starts. | The toolbox loads with no tools. |
| Two toolboxes have a tool with the same name. | `get` and `invoke` use the toolbox that loads last. The log has a `tool name collision` warning. |

`ovos.tools.list` shows both entries of a duplicate name. `get` and `invoke` give no error for a duplicate name. [Issue 14](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools/issues/14) tracks this limit. Give each tool a specific name. To call the tool of one toolbox, use its [toolbox topic](bus-messages.md#toolbox-topics).

## Add a toolbox while the service runs

Install the package, then send `ovos.tools.reload`. The reload leaves the previous toolbox objects on the bus, so restart the PHAL service when you can. See [`ovos.tools.reload`](bus-messages.md#ovostoolsreload).

## More information

The manual page [Agent tool plugins](https://openvoiceos.github.io/beta-technical-manual/tool-plugins/) describes the `ToolBox` contract.

---
[← Prev](bus-messages.md) · [Home](index.md)
