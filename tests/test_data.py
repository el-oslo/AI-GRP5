import pandas as pd
import pytest

from housepredict.data import MAPPING, NUMERIC, split, validate, verify_digest
from housepredict.preprocessing import build_preprocessor


def source_rows() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Order": range(1, 11),
            "PID": [1, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            "SalePrice": 100_000,
            "Gr Liv Area": 1000,
            "Overall Qual": 5,
            "Year Built": 1990,
            "Bedroom AbvGr": 3,
            "Full Bath": 2,
            "Garage Cars": 1,
            "Neighborhood": "NAmes",
            "Lot Area": 5000,
            "Total Bsmt SF": 0,
        }
    )


def test_split_is_reproducible_and_keeps_parcels_together():
    raw = source_rows()
    first = split(validate(raw))
    second = split(validate(raw.iloc[::-1]))
    assert set(first[0]["PID"]).isdisjoint(first[1]["PID"])
    assert sum(map(len, first)) == len(raw)
    assert [part["Order"].tolist() for part in first] == [
        part["Order"].tolist() for part in second
    ]


@pytest.mark.parametrize(
    ("column", "value"),
    [("SalePrice", 0), ("Garage Cars", -1), ("Overall Qual", 11), ("Neighborhood", 7)],
)
def test_invalid_source_values_are_rejected(column, value):
    raw = source_rows()
    raw[column] = value
    with pytest.raises(ValueError):
        validate(raw)


def test_digest_rejects_unverified_bytes():
    with pytest.raises(ValueError, match="SHA-256"):
        verify_digest(b"changed")


@pytest.mark.parametrize("scale_numeric", [True, False])
def test_preprocessing_uses_only_training_statistics(scale_numeric):
    features = validate(source_rows())[list(MAPPING.values())]
    train = features.iloc[:2].copy()
    train["GrLivArea"] = [100, 300]
    validation = features.iloc[2:4].copy()
    validation["GrLivArea"] = [10_000, float("nan")]
    validation["Neighborhood"] = ["Unseen", None]

    pipeline = build_preprocessor(scale_numeric=scale_numeric)
    pipeline.fit(train)
    transformed = pipeline.transform(validation)
    area = NUMERIC.index("GrLivArea")
    assert transformed[1, area] == pytest.approx(0 if scale_numeric else 200)
    assert transformed[:, -1].tolist() == [0, 1]
    assert transformed.shape[1] == len(NUMERIC) + 1
