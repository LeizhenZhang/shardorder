# shardorder

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/shardorder/main/docs/assets/banner-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/shardorder/main/docs/assets/banner.svg" alt="shardorder: Change shard order, preserve dataset meaning.">
</picture>

[![Documentation Status](https://github.com/LeizhenZhang/shardorder/actions/workflows/docs.yml/badge.svg)](https://leizhenzhang.github.io/shardorder/) [![Tests](https://github.com/LeizhenZhang/shardorder/actions/workflows/test.yml/badge.svg)](https://github.com/LeizhenZhang/shardorder/actions/workflows/test.yml) [![PyPI version](https://img.shields.io/pypi/v/shardorder?color=0369a1)](https://pypi.org/project/shardorder/) [![Python requirement](https://img.shields.io/badge/Python-%3E%3D3.10-3776AB?logo=python&logoColor=white)](https://github.com/LeizhenZhang/shardorder/blob/main/pyproject.toml) [![License](https://img.shields.io/github/license/LeizhenZhang/shardorder)](https://github.com/LeizhenZhang/shardorder/blob/main/LICENSE)

[![Release History](https://img.shields.io/badge/%E2%9C%8D%EF%B8%8F_Release_History%21--None.svg?style=social&logo=github)](https://github.com/LeizhenZhang/shardorder/releases) [![GitHub stars](https://img.shields.io/github/stars/LeizhenZhang/shardorder?style=social)](https://github.com/LeizhenZhang/shardorder/stargazers)

[Documentation](https://leizhenzhang.github.io/shardorder/) · [Quick start](#quick-start) · [User guide](https://leizhenzhang.github.io/shardorder/guide/) · [API reference](https://leizhenzhang.github.io/shardorder/reference/) · [Examples](https://leizhenzhang.github.io/shardorder/examples/) · [Release history](https://github.com/LeizhenZhang/shardorder/releases)

Check local pandas loaders for unintended file-order dependence.

## What it does

- Compare schema, types, values and declared units.
- Preserve duplicate multiplicities in multiset mode.
- Report unstable loaders and replayable order failures.

## Install

```sh
python -m pip install shardorder==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](https://leizhenzhang.github.io/shardorder/validation/) for the interpreters and integrations actually tested.

## Quick start

```python
import pandas as pd

from shardorder import verify_loader

files = ["part-00001.parquet", "part-00002.parquet", "part-00003.parquet"]


def loader(order):
    return pd.DataFrame(
        {"sample_id": [files.index(path) for path in order], "value": [1] * len(order)}
    )


report = verify_loader(loader, files, key="sample_id", permutations=100, seed=42)
assert report.status == "PASS" and report.unique_permutations == 6
print(report.to_json())
```

An executable version is available in `examples/shards.py`.

## How it works

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/shardorder/main/docs/assets/workflow-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/shardorder/main/docs/assets/workflow.svg" alt="shardorder workflow">
</picture>

## Documentation

| Start here | What you will find |
|---|---|
| [Getting started](https://leizhenzhang.github.io/shardorder/getting-started/) | Installation, first run and environment requirements |
| [User guide](https://leizhenzhang.github.io/shardorder/guide/) | Project-specific behavior, options and supported inputs |
| [API and CLI reference](https://leizhenzhang.github.io/shardorder/reference/) | Source-derived interfaces and command entry points |
| [Examples](https://leizhenzhang.github.io/shardorder/examples/) | Runnable examples and configuration recipes |
| [Validation and limits](https://leizhenzhang.github.io/shardorder/validation/) | Actual checks and compatibility boundaries |
| [Troubleshooting](https://leizhenzhang.github.io/shardorder/troubleshooting/) | Common failure states and what to inspect |
| [Release history](https://github.com/LeizhenZhang/shardorder/blob/main/CHANGELOG.md) | Published version history and unreleased changes |

## Release status

Current PyPI release: **0.1.0**. Install from PyPI with the command above.

Documentation follows the current `main` branch. Version-tagged source is available from [GitHub Releases](https://github.com/LeizhenZhang/shardorder/releases).

## Contributing

See [CONTRIBUTING.md](https://github.com/LeizhenZhang/shardorder/blob/main/CONTRIBUTING.md) for local checks, documentation builds and issue guidance.

## License

[MIT License](https://github.com/LeizhenZhang/shardorder/blob/main/LICENSE). Copyright (c) 2026 Leizhen Zhang.
