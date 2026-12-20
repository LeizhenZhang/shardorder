# Examples

## `shards.py`

[Source](https://github.com/LeizhenZhang/shardorder/blob/main/examples/shards.py)

```sh
python examples/shards.py
```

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
