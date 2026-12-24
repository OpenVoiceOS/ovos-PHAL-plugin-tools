# AGENTS.md

This repository holds one PHAL plugin. It puts installed `opm.agents.toolbox` plugins on the OVOS messagebus.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_phal_plugin_tools/__init__.py` | The plugin class `OVOSToolsPHALPlugin` and its four bus handlers. |
| `ovos_phal_plugin_tools/version.py` | The version block. The release workflows write it. |
| `pyproject.toml` | Metadata, dependencies and the `opm.phal` entry point. |
| `test/` | Unit, end-to-end and ovoscope tests. They use `FakeBus`. |
| `docs/` | User pages, and `check_examples.py` that compares them with the source. |

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/python -m pytest test
uvx ruff check .
python3 docs/check_examples.py
```

- `.github/workflows/build-tests.yml` installs the `test` extra and runs `pytest` on `test`.
- `.github/workflows/coverage.yml` measures `ovos_phal_plugin_tools` over `test/`, with no minimum.
- `.github/workflows/lint.yml` runs ruff and actionlint. A ruff finding does not fail the job. An actionlint finding in a workflow file fails it. The shared workflow pins the ruff release, so a local result can differ.
- `.github/workflows/opm-check.yml` checks the plugin entry point.

## Rules

- Keep one version block in `version.py`. `test/test_single_version_block.py` enforces this.
- Do not edit `version.py` by hand.
- Create each toolbox as `cls(config=..., bus=...)`. Do not pass `toolbox_id`. `test/test_unit.py` enforces this.
- Give each toolbox the block of `self.config` with its entry point name. `test/test_unit.py` enforces this.
- A toolbox that raises an exception in `__init__` must not stop the plugin. `test/test_extended.py` enforces this.
- Run `python3 docs/check_examples.py` after a change of a topic, a reply field or an error message.
