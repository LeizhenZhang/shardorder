"""Bounded permutation checks for trusted local pandas loaders."""

import datetime
import itertools
import json
import math
import numbers
import random
from collections import Counter
from dataclasses import asdict, dataclass

import pandas as pd


class CallBudgetExceeded(Exception):
    pass


def _scalar(value):
    if value is None or value is pd.NA or pd.isna(value):
        return ("null",)
    if isinstance(value, bool):
        return ("bool", value)
    if isinstance(value, numbers.Integral):
        return ("int", int(value))
    if isinstance(value, numbers.Real):
        return ("float", float(value).hex())
    if isinstance(value, (str, bytes)):
        return (type(value).__name__, value)
    if isinstance(value, (datetime.date, datetime.time, pd.Timestamp, pd.Timedelta)):
        return (type(value).__name__, str(value))
    raise TypeError("Only scalar string, numeric, time, bytes and null cells are supported")


def _snapshot(frame, key):
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Loader must return a pandas DataFrame")
    if not frame.columns.is_unique:
        raise ValueError("Column names must be unique")
    if key is not None and (
        key not in frame or frame[key].isna().any() or frame[key].duplicated().any()
    ):
        raise ValueError(
            "Declared key must exist and be non-null and unique; use key=None for a multiset"
        )
    rows = Counter(
        tuple(_scalar(value) for value in row) for row in frame.itertuples(index=False, name=None)
    )
    units = frame.attrs.get("units", {})
    if not isinstance(units, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in units.items()
    ):
        raise ValueError("attrs[units] must map column names to unit labels")
    return {
        "schema": tuple(frame.columns),
        "dtype": tuple(str(dtype) for dtype in frame.dtypes),
        "units": dict(units),
        "values": rows,
    }


def _differences(a, b):
    if "exception" in a or "exception" in b:
        return ["exception"] if a != b else []
    return [field for field in ("schema", "dtype", "units", "values") if a[field] != b[field]]


@dataclass
class OrderReport:
    status: str
    seed: int
    unique_permutations: int
    calls: int
    fields: list[str]
    baseline_order: list[str]
    violating_order: list[str] | None
    minimal_files: list[str] | None
    reason: str | None
    replay: str = "verify_loader(your_loader, baseline_order, key=your_key, permutations=..., seed=seed); replay violating_order directly"
    scope: str = "Sampled unique orders only; two repeat observations per order. No universal invariance or globally minimal subset claim."

    def to_dict(self):
        return asdict(self)

    def to_json(self):
        return json.dumps(self.to_dict(), indent=2)


def verify_loader(
    loader, files, *, key=None, permutations=100, seed=0, max_calls=1000, order_independent=True
):
    files = list(map(str, files))
    if not order_independent:
        return OrderReport(
            "DISABLED",
            seed,
            0,
            0,
            [],
            files,
            None,
            None,
            "Order-dependent data explicitly declared",
        )
    if not files or len(files) != len(set(files)) or permutations < 1 or max_calls < 2:
        raise ValueError("Provide distinct files, positive permutations and max_calls >= 2")
    calls, checked = 0, 0

    def load(order):
        nonlocal calls
        if calls >= max_calls:
            raise CallBudgetExceeded
        calls += 1
        try:
            frame = loader(list(order))
        except Exception as exc:  # noqa: BLE001 - trusted loader exception is an observed result
            return {"exception": (type(exc).__name__, str(exc))}
        return _snapshot(frame, key)

    def stable(order):
        first = load(order)
        if first != load(order):
            return None
        return first

    baseline = stable(files)
    if baseline is None:
        return OrderReport(
            "INCONCLUSIVE",
            seed,
            1,
            calls,
            [],
            files,
            None,
            None,
            "Same order produced different results",
        )
    if "exception" in baseline:
        return OrderReport(
            "ERROR", seed, 1, calls, ["exception"], files, None, None, "Baseline loader failed"
        )
    rng = random.Random(seed)
    limit = min(permutations, math.factorial(len(files)))
    if len(files) <= 8:
        orders = list(itertools.permutations(files))
        rng.shuffle(orders)
        orders = [tuple(files), *(order for order in orders if order != tuple(files))][:limit]
    else:
        seen = {tuple(files)}
        orders = [tuple(files)]
        for _ in range(limit * 20):
            if len(orders) >= limit:
                break
            order = tuple(rng.sample(files, len(files)))
            if order not in seen:
                seen.add(order)
                orders.append(order)
    violating, fields = None, []
    try:
        for order in orders:
            result = baseline if list(order) == files else stable(order)
            checked += 1
            if result is None:
                return OrderReport(
                    "INCONCLUSIVE",
                    seed,
                    checked,
                    calls,
                    [],
                    files,
                    list(order),
                    None,
                    "Repeated order is unstable",
                )
            differences = _differences(baseline, result)
            if differences and violating is None:
                violating, fields = list(order), differences
        if violating is not None:
            minimal = list(files)
            changed = True
            while changed and len(minimal) > 1:
                changed = False
                for filename in list(minimal):
                    candidate = [f for f in minimal if f != filename]
                    base_order = [f for f in files if f in candidate]
                    bad_order = [f for f in violating if f in candidate]
                    if base_order == bad_order:
                        continue
                    left, right = stable(base_order), stable(bad_order)
                    if left is None or right is None:
                        return OrderReport(
                            "INCONCLUSIVE",
                            seed,
                            checked,
                            calls,
                            fields,
                            files,
                            violating,
                            minimal,
                            "Subset replay is unstable",
                        )
                    if _differences(left, right):
                        minimal, changed = candidate, True
                        break
            return OrderReport(
                "FAIL", seed, checked, calls, fields, files, violating, minimal, None
            )
    except CallBudgetExceeded:
        return OrderReport(
            "FAIL" if violating else "INCONCLUSIVE",
            seed,
            checked,
            calls,
            fields,
            files,
            violating,
            locals().get("minimal"),
            "Call budget reached; retain observed witness",
        )
    return OrderReport(
        "PASS",
        seed,
        checked,
        calls,
        [],
        files,
        None,
        None,
        None if len(orders) == limit else "Sampling attempt limit reached",
    )
