# Boston House Price Valuation (Day 81 Capstone)

A multivariable linear regression model that values residential property in
1970s Boston. The scenario is a real estate developer that wants a price
estimate for a project before it starts. The notebook explores the data,
trains a regression on 13 features of each area, checks its coefficients and
residuals, improves it with a log transformation of the target, and then
uses it to value both an average property and a custom one.

## Dataset

`boston.csv`: the classic Boston house price dataset (Harrison & Rubinfeld, 1978).

- **506 areas** (census tracts), no missing values or duplicates
- **13 features**, e.g. `RM` (average rooms per dwelling), `LSTAT` (% lower-status
  population), `NOX` (pollution), `DIS` (distance to employment centres),
  `PTRATIO` (pupil-teacher ratio), `CHAS` (borders the Charles River)
- **Target:** `PRICE`, the median home value in **$000s**

> **Note on the `B` column:** `B` is calculated from the proportion of Black
> residents in each town. Encoding race as a price feature is a known ethical
> problem with this dataset, which is why it was removed from scikit-learn.
> This project uses it only to follow the course and does not recommend it for
> real valuation work.

## Key findings

- `PRICE` is right-skewed and capped at **$50,000**. 16 areas sit exactly at the cap.
- `RAD = 24` and `INDUS = 18.1` mark the **same 132 areas**, most likely central Boston.
- `RM` (positive) and `LSTAT` (negative) have the strongest relationships with price.
- Log-transforming the target improved the **test r² from 0.67 to 0.74** and
  reduced the **residual skew from 1.46 to 0.09**.

## Results

| Model | Train r² | Test r² | Residual skew |
| --- | --- | --- | --- |
| Original prices | 0.75 | 0.67 | 1.46 |
| Log prices | 0.79 | 0.74 | 0.09 |

Using the log model:

- **Average property** (mean of every feature): about **$20,703**
- **Custom property** (8 rooms, next to the river, 20 students per teacher,
  distance 5, high pollution, low poverty): about **$25,792**

## Tools

pandas, NumPy, seaborn, matplotlib, plotly, scikit-learn

## How to run

```bash
pip install -r requirements.txt
jupyter notebook "Multivariable_Regression_and_Valuation_Model_(start).ipynb"
```

Run all cells. `boston.csv` must be in the same folder as the notebook.

## Credit

Based on the Day 81 capstone of Dr. Angela Yu's
[100 Days of Code: The Complete Python Pro Bootcamp](https://www.udemy.com/course/100-days-of-code/).
