# ovos-PHAL-plugin-tools

<!-- agent-hint
covers: what the plugin does, how to install and configure it, and one call over the messagebus
source: ovos_phal_plugin_tools/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) PHAL plugin puts installed tool plugins on the messagebus. A skill, an agent or a script on the bus can list the tools, read their schemas and call them.

A tool plugin is a `ToolBox` class from [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager), in the `opm.agents.toolbox` entry point group. This plugin has no tools of its own.

## Install

```bash
uv pip install --prerelease=allow ovos-PHAL-plugin-tools
```

Use `--prerelease=allow`: each release of this plugin is a prerelease, and it needs a prerelease of `ovos-plugin-manager`.

1. Install the plugin in the environment that runs the PHAL service ([ovos-PHAL](https://github.com/OpenVoiceOS/ovos-PHAL)).
2. Install one or more tool plugins in the same environment.
3. Restart the PHAL service.

Each client on the messagebus can call each tool. The plugin does no permission check.

## Configuration

The PHAL service loads the plugin when it is installed, so you need no configuration. To change a setting, add this block to `mycroft.conf`:

```json
{
  "PHAL": {
    "ovos-phal-plugin-tools": {
      "enabled": true,
      "my-math-tools": {}
    }
  }
}
```

| Key | Default | Effect |
| :--- | :--- | :--- |
| `enabled` | `true` | Set it to `false` to stop the PHAL service from loading the plugin. |
| `<toolbox entry point name>` | `{}` | The plugin gives this block to that toolbox as its configuration. |

In the example, `my-math-tools` is the entry point name of one toolbox.

## Example

This script calls the `add` tool of the [example toolbox](docs/toolboxes.md). The messagebus and the PHAL service must run.

```python
from ovos_bus_client import Message, MessageBusClient

bus = MessageBusClient()
bus.run_in_thread()
bus.connected_event.wait(10)

reply = bus.wait_for_response(
    Message("ovos.tools.invoke", {"name": "add", "args": {"a": 3, "b": 4}})
)
print(reply.data)
bus.close()
```

```text
{'name': 'add', 'result': {'result': 7}}
```

## Bus API reference

The plugin answers each request on the request topic with the suffix `.response`.

| Message | Request data | Result |
| :--- | :--- | :--- |
| `ovos.tools.list` | none | The schemas of all tools. |
| `ovos.tools.get` | `name` | The schema of one tool. |
| `ovos.tools.invoke` | `name`, `args` | The result of one tool call. |
| `ovos.tools.reload` | none | The toolboxes that the plugin loads again. |

[Bus messages](docs/bus-messages.md) gives the reply fields and the errors.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Bus messages](docs/bus-messages.md) | Request data, reply fields, errors and the topics of each toolbox. |
| [Toolboxes](docs/toolboxes.md) | How to write a tool plugin, and how this plugin loads it. |
| [OVOS technical manual: share tools on the messagebus](https://openvoiceos.github.io/beta-technical-manual/ai-agent-bus-tools/) | The place of this plugin among the AI agent parts of OpenVoiceOS. |

## Credits

[TigreGótico](https://tigregotico.pt) develops this plugin for [OpenVoiceOS](https://openvoiceos.org).

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund), a fund established by [NLnet](https://nlnet.nl) with financial support from the European Commission's [Next Generation Internet](https://ngi.eu) programme, under the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en) under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

Apache 2.0. See [LICENSE](LICENSE).
