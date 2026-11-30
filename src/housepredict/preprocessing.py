"""Build an unfitted transformer to place inside each model pipeline."""

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .data import NUMERIC


def build_preprocessor(*, scale_numeric: bool) -> ColumnTransformer:
    numeric = SimpleImputer(strategy="median", keep_empty_features=True)
    return ColumnTransformer(
        [
            ("numeric", make_pipeline(numeric, StandardScaler()) if scale_numeric else numeric, NUMERIC),
            (
                "neighborhood",
                make_pipeline(
                    SimpleImputer(strategy="most_frequent", keep_empty_features=True),
                    OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                ),
                ["Neighborhood"],
            ),
        ]
    )
