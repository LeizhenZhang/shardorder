# Troubleshooting

## The declared key has duplicates

Choose a genuinely unique non-null key or explicitly use key=None for duplicate-preserving multiset comparison.

## Repeated reads of one order differ

The result is INCONCLUSIVE. Stabilize the trusted loader before attributing a difference to file order.

## Parquet support is missing

Provide a loader using your chosen reader and install its dependency separately. shardorder itself compares pandas DataFrames.

For a reproducible issue, include the installed version, relevant options, expected behavior and a small synthetic input.
