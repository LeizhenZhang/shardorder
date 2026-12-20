# API and CLI reference

The import package is `shardorder`. The following interfaces are taken from the current source declarations. See the [user guide](guide.md) for input contracts, outcome semantics and operational limits.

## Package exports

```python
from shardorder import OrderReport, verify_loader
```

## `OrderReport`

| Field | Annotation |
|---|---|
| `status` | `str` |
| `seed` | `int` |
| `unique_permutations` | `int` |
| `calls` | `int` |
| `fields` | `list[str]` |
| `baseline_order` | `list[str]` |
| `violating_order` | `list[str] \| None` |
| `minimal_files` | `list[str] \| None` |
| `reason` | `str \| None` |
| `replay` | `str` |
| `scope` | `str` |

Public methods and properties: `to_dict`, `to_json`.

[Implementation source](https://github.com/LeizhenZhang/shardorder/blob/main/src/shardorder/check.py)

## `verify_loader`

```python
verify_loader(loader, files, *, key=None, permutations=100, seed=0, max_calls=1000, order_independent=True)
```

[Implementation source](https://github.com/LeizhenZhang/shardorder/blob/main/src/shardorder/check.py)

## Implementation modules

- [`shardorder.__init__`](https://github.com/LeizhenZhang/shardorder/blob/main/src/shardorder/__init__.py)
- [`shardorder.check`](https://github.com/LeizhenZhang/shardorder/blob/main/src/shardorder/check.py)
