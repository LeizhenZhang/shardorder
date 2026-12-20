# shardorder

Check that a trusted local pandas loader returns the same dataset when its input files are reordered. Pure row-order changes are allowed; data, duplicate multiplicities, schema, dtypes and declared units must stay stable.

```python
from shardorder import verify_loader
report = verify_loader(loader=load_dataset, files=parquet_files,
                       key="sample_id", permutations=100, seed=42)
print(report.to_json())
```

The callable accepts a list of file paths and returns a DataFrame. This package does not read Parquet itself. Supply your normal reader and its dependency. `key` must exist, be non-null and unique. To compare row multisets preserving duplicate counts, explicitly use `key=None`. Row indexes are ignored. Column names/order and dtype strings are compared, along with exact scalar cell contents. Null variants compare as null; dtype differences remain visible. Supported cells are scalar strings, bytes, numbers, times and nulls. Nested object cells are outside this release. Unit labels may be declared with `frame.attrs["units"] = {"value": "cm"}`; units cannot be inferred from values.

Each evaluated order is read twice. Same-order instability yields INCONCLUSIVE, including during subset replay. A stable order-specific exception is a difference. A baseline exception yields ERROR. `max_calls` bounds reader invocations; exhaustion retains a known failure witness or returns INCONCLUSIVE if none was found. This is a call-count bound, not a reader timeout: use a trusted reader with its own time limits.

Small file sets enumerate up to the requested number of unique permutations; larger sets use seeded bounded sampling. The report records the actual unique count, seed, calls, fields, baseline/violating orders and a smaller replayable file set. No global-minimum or universal-invariance claim is made. A greedy deletion pass reduces a detected witness within the call budget. Reproduce by loading the two reported orders (filtered to `minimal_files`) with the same reader and options. `order_independent=False` explicitly disables the check for data where order is intentional.

The included tests use three simulated `.parquet` shard names and real DataFrames. They cover reordered rows, missing columns, types, units, nulls, exceptions, duplicates, nondeterminism and call bounds. They do not claim an actual Parquet-engine integration. `examples/shards.py` is fully offline.

Local development release. Licensed under the MIT License. See [LICENSE](LICENSE).

Source: https://github.com/LeizhenZhang/shardorder
