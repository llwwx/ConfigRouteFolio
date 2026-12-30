<div align="center">

<img src="assets/banner.svg" alt="ConfigRouteFolio · Three routes show what moves, what retires and what fills a missing value" width="100%">

**Preview a config migration and distinguish mapped fields, intentional retirements and applied defaults.**

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/ConfigRouteFolio/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

Dropping an obsolete flag and accidentally losing a required setting look similar in a diff. Keep **a reason for each retirement** and verify what reaches the new config.

## One minute · Migrate to a version with different fields

The new runtime removes `/legacy_flag` and requires `/runtime/timeout`. Record `"retire":{"/legacy_flag":"removed in v2"}` and `"defaults":{"/runtime/timeout":30}`. The mapped model wins over its fallback.

Run from the checkout with Python 3.11+. No install needed.

```bash
python configroutefolio.py examples/retire_and_default.json --json
```

[Input](examples/retire_and_default.json) · [Full report](examples/retire_and_default.report.json) · Exit `0` · `details.preview`

```json
{"runtime": {"model": "local", "timeout": 30}}
```

Use JSON Pointer keys up to 60 segments. Retire only existing, unmapped source leaves with a nonblank reason. Defaults fill missing destination leaves, including required fields. Arrays and empty objects are leaves. Prefix collisions still block the preview. Inspect `details.retired` and `details.defaulted` before applying a migration externally. No configuration files are written.

<img src="assets/demo.svg" alt="retire_and_default.json · ConfigRouteFolio terminal output and exit 0" width="100%">

## Why ConfigRouteFolio?

- A required leaf disappears.
- Two sources target one path.
- A scalar blocks a nested destination.

<img src="assets/concept.svg" alt="Three routes show what moves, what retires and what fills a missing value" width="100%">

The mapped `local` value survives its `fallback` default. Only `/runtime/timeout` receives a default. The retired flag stays in the audit record.

## Quick start

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python configroutefolio.py examples/clean.json
python -m pip install .
configroutefolio examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
configroutefolio examples/flagged.json
```

## How it works

Map leaves one to one into a new object, preserving value types. Arrays and empty objects move as whole leaves. Omitted, duplicate or unknown sources, conflicting destinations and missing required targets make the preview `null`. A destination cannot also be an ancestor of another destination.

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from configroutefolio import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["mappings"][0]["to"] = "/runtime"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "source_leaves": 3,
  "mapped_leaves": 3,
  "errors": 1,
  "omitted": 0,
  "required_missing": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
configroutefolio examples/clean.json --json > report.json
```

## Input and output

Supply a nonempty `source` object and a `mappings` list with explicit `from` and `to` pointers to leaves. An optional `required` list names mandatory destination leaves. Paths start with `/` and can have at most 60 segments. No implicit copies or value conversions occur.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `source` | object (2) | object (2) |
| `mappings` | array (3) | array (3) |
| `required` | array (1) | — |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `source_leaves` | `3` | `3` |
| `mapped_leaves` | `3` | `3` |
| `errors` | `0` | `1` |
| `omitted` | `0` | `0` |
| `required_missing` | `0` | `0` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
configroutefolio [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Redact sensitive values before running the preview because they appear in the report. This dry run executes no user code and writes no configuration files.

## Related work

Paths follow [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html). In a key, encode `~` as `~0` and `/` as `~1`. The preview is separate from the source. No JSON Patch operations are applied.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
