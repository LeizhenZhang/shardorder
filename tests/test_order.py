import pandas as pd
import pytest

from shardorder import verify_loader

FILES = ["part-00001.parquet", "part-00002.parquet", "part-00003.parquet"]


def stable(files):
    return pd.DataFrame({"sample_id": [FILES.index(f) for f in files], "value": [1] * len(files)})


def test_row_order_invariance_and_finite_unique_permutations():
    report = verify_loader(stable, FILES, key="sample_id", permutations=100, seed=7)
    assert report.status == "PASS" and report.unique_permutations == 6
    assert report.seed == 7


@pytest.mark.parametrize(
    "defect,field",
    [
        ("missing", "schema"),
        ("dtype", "dtype"),
        ("units", "units"),
        ("null", "values"),
        ("error", "exception"),
    ],
)
def test_order_defects_are_reported_and_minimized(defect, field):
    def loader(files):
        frame = stable(files)
        if (
            files.index(FILES[0]) > files.index(FILES[1])
            if FILES[0] in files and FILES[1] in files
            else False
        ):
            if defect == "missing":
                frame = frame.drop(columns="value")
            if defect == "dtype":
                frame["value"] = frame["value"].astype(float)
            if defect == "units":
                frame.attrs["units"] = {"value": "cm"}
            if defect == "null":
                frame.loc[0, "value"] = None
            if defect == "error":
                raise RuntimeError("order rejected")
        return frame

    report = verify_loader(loader, FILES, key="sample_id", permutations=100)
    assert report.status == "FAIL"
    assert field in report.fields
    assert len(report.minimal_files) == 2
    assert set(report.minimal_files) == set(FILES[:2])


def test_duplicate_keys_require_explicit_multiset():
    def loader(files):
        return pd.DataFrame({"id": [1, 1], "value": [3, 3]})

    with pytest.raises(ValueError, match="unique"):
        verify_loader(loader, FILES, key="id")
    assert verify_loader(loader, FILES, key=None).status == "PASS"

    def lossy(files):
        return pd.DataFrame({"id": [1] * (1 if files[0] == FILES[0] else 2)})

    assert verify_loader(lossy, FILES, key=None).status == "FAIL"


def test_same_order_instability_is_unknown_and_bounded():
    counter = 0

    def changing(files):
        nonlocal counter
        counter += 1
        return pd.DataFrame({"id": [1], "v": [counter]})

    assert verify_loader(changing, FILES, key="id").status == "INCONCLUSIVE"
    report = verify_loader(stable, FILES, key="sample_id", max_calls=2)
    assert report.status == "INCONCLUSIVE" and report.calls == 2


def test_declared_order_dependence_is_disabled():
    def forbidden(files):
        raise AssertionError("not called")

    assert verify_loader(forbidden, FILES, order_independent=False).status == "DISABLED"
