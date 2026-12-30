<div align="center">

<img src="assets/banner.zh-CN.svg" alt="ConfigRouteFolio · 三条路径分别显示迁移、退役和默认补全" width="100%">

**预览配置迁移，分清已映射、主动退役及需要填入默认值的字段。**

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/ConfigRouteFolio/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

有意删除旧开关和意外丢失必要配置，在差异视图中可能很相似。为每个退役字段保留**明确理由**，再核对新配置最终包含什么。

## 一分钟上手 · 迁移到字段不同的新版本

新版运行时移除 `/legacy_flag`，新增必填字段 `/runtime/timeout`。用 `"retire":{"/legacy_flag":"removed in v2"}` 和 `"defaults":{"/runtime/timeout":30}` 声明这两个变化。已有模型映射优先于默认值。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python configroutefolio.py examples/retire_and_default.json --json
```

[完整输入](examples/retire_and_default.json) · [完整报告](examples/retire_and_default.report.json) · 退出码 `0` · `details.preview`

```json
{"runtime": {"model": "local", "timeout": 30}}
```

键采用最多 60 段的 JSON Pointer。只允许退役存在且未映射的源叶子，并填写非空理由。默认值只填补缺失的目标叶子，也可满足必填要求。数组和空对象视为叶子。前缀冲突仍会阻止预览。实际迁移前请复核 `details.retired` 和 `details.defaulted`。工具不会写配置文件。

<img src="assets/demo.zh-CN.svg" alt="retire_and_default.json 的终端结果及退出码 0" width="100%">

## 为什么用 ConfigRouteFolio

- 迁移后缺少必填叶子。
- 多个来源写入同一路径。
- 标量占用了嵌套对象的位置。

<img src="assets/concept.zh-CN.svg" alt="三条路径分别显示迁移、退役和默认补全" width="100%">

映射得到的 `local` 优先于默认值 `fallback`。只有 `/runtime/timeout` 使用默认值。已退役的标志仍保留在审计记录里。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python configroutefolio.py examples/clean.json
python -m pip install .
configroutefolio examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
configroutefolio examples/flagged.json
```

## 工作原理

把叶值一一映射到新对象，保留原始类型。数组和空对象按完整叶值迁移。遗漏、重复或未知的来源、目标冲突以及缺少必需目标都会使预览为 `null`。目标路径也不能同时是其他目标的祖先。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "source_leaves": 3,
  "mapped_leaves": 3,
  "errors": 1,
  "omitted": 0,
  "required_missing": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
configroutefolio examples/clean.json --json > report.json
```

## 输入与输出

`source` 为非空对象。`mappings` 列表逐项用 `from` 和 `to` 明确指定来源和目标叶路径。可选的 `required` 列出必需目标叶路径。路径以 `/` 开头，至多 60 段。工具不隐式复制字段或转换值。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `source` | 对象 (2) | 对象 (2) |
| `mappings` | 数组 (3) | 数组 (3) |
| `required` | 数组 (1) | — |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `source_leaves` | `3` | `3` |
| `mapped_leaves` | `3` | `3` |
| `errors` | `0` | `1` |
| `omitted` | `0` | `0` |
| `required_missing` | `0` | `0` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
configroutefolio [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

预览报告会包含配置值，运行前请先脱敏。预演不执行用户代码，也不写入配置文件。

## 相关规范

路径遵循 [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html)。键名中的 `~` 编码为 `~0`，`/` 编码为 `~1`。预览与源对象分离，不执行 JSON Patch 操作。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
