# Getting started

## Install

```sh
python -m pip install shardorder==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](validation.md) for the interpreters and integrations actually tested.

## Run the first example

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

## Continue

Read the [user guide](guide.md) for the full behavior contract and the [troubleshooting guide](troubleshooting.md) for incomplete or failed outcomes.
