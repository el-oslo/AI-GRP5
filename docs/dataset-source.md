# Ames Housing source manifest

| Field | Observed value |
|---|---|
| Dataset | OpenML `house_prices`, ID `42165`, version `1` |
| Metadata | https://www.openml.org/api/v1/json/data/42165 |
| ARFF artifact | https://openml.org/data/v1/download/21754539/house_prices.arff |
| Publisher MD5 and computed MD5 | `d5ca59f8d02b1b1c127034392c0f995f` |
| Computed SHA-256 | `10db9fe72ed693212a222e39981133ec1b3ee5090d7f2caf2461190a4ad51279` |
| Shape | 1,460 rows, 81 attributes per row, 1,460 positive integer labels |
| Target | `SalePrice`, historical USD |
| Terms | OpenML reports `NA`. The upstream competition terms are pending verification. |

The canonical input names match the ARFF header exactly.

| Source and canonical field | ARFF type | Unit |
|---|---|---|
| `GrLivArea` | Integer | Square feet |
| `OverallQual` | Integer | Quality score |
| `YearBuilt` | Integer | Year |
| `BedroomAbvGr` | Integer | Count |
| `FullBath` | Integer | Count |
| `GarageCars` | Integer | Vehicle capacity |
| `Neighborhood` | String | Category |
| `LotArea` | Integer | Square feet |
| `TotalBsmtSF` | Integer | Square feet |

`Id` has 1,460 unique values. It identifies source rows and is excluded from the predictor list. The split review still needs to establish what evidence the dataset supplies about repeated properties.
