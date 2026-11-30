# Ames Housing source manifest

## Selected coursework dataset

Dean De Cock, *Ames, IA Real Estate Data*, Journal of Statistics Education, 2011 archive release. Accessed 2026-11-30. The archive supplies a single named release without a numeric version.

- Source artifact: https://jse.amstat.org/v19n3/decock/AmesHousing.txt
- SHA-256: `6cfe6cb525ba437de428653a1040e2aed7d696640bf75203786a6d7a0e67cfcc`
- Shape: 2,930 rows and 82 columns. All targets are positive. Both `Order` and parcel identifier `PID` are unique in this release.
- Terms: Teaching use is permitted with attribution. Publication and public redistribution remain pending clarification or author consent. [Journal usage policy](https://jse.amstat.org/jse_users.htm)
- Source-to-canonical mapping: `Gr Liv Area → GrLivArea`, `Overall Qual → OverallQual`, `Year Built → YearBuilt`, `Bedroom AbvGr → BedroomAbvGr`, `Full Bath → FullBath`, `Garage Cars → GarageCars`, `Neighborhood → Neighborhood`, `Lot Area → LotArea`, `Total Bsmt SF → TotalBsmtSF`, `SalePrice → SalePrice`. Area fields use square feet and the target uses historical USD.

## Previously evaluated OpenML candidate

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
