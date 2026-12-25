# ConfigRouteFolio

**Dry-run an explicit leaf-to-leaf harness configuration migration.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Why

Flatten JSON object leaves as escaped JSON Pointers (arrays and empty objects are atomic). Apply one-to-one source/target mappings to a fresh target object layout, preserve value types, and report omissions, collisions, unknown mappings and path prefix conflicts.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
configroutefolio examples/clean.json
configroutefolio examples/flagged.json --json
```

Or run without installing: `python configroutefolio.py examples/clean.json`.

## Input contract

source JSON object; mappings [{from,to}] exact JSON Pointer paths for leaves, nonempty destination paths, optional required target leaf pointer list. No implicit copy or transformations. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from configroutefolio import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
source_leaves: 3
mapped_leaves: 3
errors: 0
omitted: 0
required_missing: 0
exit: 0
```
### Flagged fixture

```text
source_leaves: 3
mapped_leaves: 3
errors: 1
omitted: 0
required_missing: 0
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Limits

Dry run only; no file changes or arbitrary code. Arrays are copied as whole leaves. Report includes config values, so use redacted fixtures.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.

## Related work

Path syntax uses [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html). Unlike JSON Patch, the input is mapped into a separate preview instead of mutating the source.
