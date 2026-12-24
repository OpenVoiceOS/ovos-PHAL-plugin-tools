# Bus messages

<!-- agent-hint
covers: the four ovos.tools messages, their replies and errors, and the toolbox topics
source: ovos_phal_plugin_tools/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/toolboxes.md
-->

Use this page to send a request to the plugin and to read its reply. The reply topic is the request topic with the suffix `.response`.

## `ovos.tools.list`

The request has no data.

| Reply field | Content |
| :--- | :--- |
| `tools` | A list with one entry for each tool of each loaded toolbox. |

Each entry has these keys:

- `name`: the tool name.
- `description`: the text that describes the tool.
- `argument_schema`: the JSON Schema of the arguments.
- `output_schema`: the JSON Schema of the result.
- `toolbox_id`: the ID of the toolbox that owns the tool.

## `ovos.tools.get`

| Request field | Required | Content |
| :--- | :--- | :--- |
| `name` | yes | The tool name. |

| Reply field | Content |
| :--- | :--- |
| `name` | The tool name. |
| `description` | The text that describes the tool. |
| `argument_schema` | The JSON Schema of the arguments. |
| `output_schema` | The JSON Schema of the result. |
| `toolbox_id` | The ID of the toolbox that owns the tool. |
| `error` | The reason of a failure. A failure reply has only this field. |

The errors are `Missing required field: 'name'` and `Unknown tool: '<name>'`.

## `ovos.tools.invoke`

| Request field | Required | Content |
| :--- | :--- | :--- |
| `name` | yes | The tool name. |
| `args` | no | The arguments of the tool, as a dictionary. The default is `{}`. |

| Reply field | Content |
| :--- | :--- |
| `name` | The tool name from the request. |
| `result` | The output of the tool, after a successful call. |
| `error` | The reason of a failure, after a failed call. |

A call of `add` with `{"a": 3, "b": 4}` on the [example toolbox](toolboxes.md) gets this reply data:

```json
{"name": "add", "result": {"result": 7}}
```

A call of a tool that no toolbox has gets this reply data:

```json
{"name": "nope", "error": "Unknown tool: 'nope'"}
```

A request without a name gets the error `Missing required field: 'name'`.

When the call fails in the toolbox, `error` holds the exception type and its message. The `ToolBox` base class raises these:

| Cause | `error` starts with |
| :--- | :--- |
| The arguments do not match the argument model. | `ValueError: Tool input validation failed` |
| The tool raises an exception. | `RuntimeError: Tool execution failed` |
| A returned dictionary does not match the output model. | `RuntimeError: Tool output validation failed` |

The reply does not hold the text of the original exception. Read the log of the PHAL service for it.

The plugin sends the reply after the tool returns. `wait_for_response` of the bus client waits 3 seconds by default, then returns `None`. Give a larger `timeout` for a slow tool.

## `ovos.tools.reload`

The request has no data. The plugin removes its list of toolboxes and loads the installed tool plugins again.

| Reply field | Content |
| :--- | :--- |
| `loaded` | The entry point names of the loaded toolboxes. |
| `total_tools` | The number of tools, added over all toolboxes. |

The reply has no tool list. Send `ovos.tools.list` to get it.

A reload does not remove the previous toolbox objects from the bus. After a reload, one call on a toolbox topic can run the tool more than one time. Restart the PHAL service to prevent this. [Issue 15](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-tools/issues/15) tracks this limit.

## Toolbox topics

The plugin gives the bus to each toolbox. The `ToolBox` base class of `ovos-plugin-manager` then subscribes the toolbox to these topics:

| Message | Request data | Reply data |
| :--- | :--- | :--- |
| `ovos.persona.tools.discover` | none | `tools`, `toolbox_id`. Each toolbox sends its own reply. |
| `ovos.persona.tools.<toolbox_id>.call` | `name`, `kwargs` | `result` or `error`, and `toolbox_id` |
| `ovos.persona.tools.call` | `toolbox_id`, `name`, `kwargs` | `result` or `error`, and `toolbox_id` |

The arguments are in `kwargs` on these topics, and in `args` on `ovos.tools.invoke`.

`ovos.persona.tools.call` needs `ovos-plugin-manager` 3.0.1a1 or later.

---
[Home](index.md) · [Next →](toolboxes.md)
