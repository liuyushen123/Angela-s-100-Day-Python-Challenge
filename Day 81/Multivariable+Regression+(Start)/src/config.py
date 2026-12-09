"""Project paths and model settings."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_DATA = PROJECT_ROOT / "data" / "raw" / "boston.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
FIGURES_DIR = PROJECT_ROOT / "outputs" / "figures"

TARGET = "PRICE"  # median home value in $000s
TEST_SIZE = 0.2
RANDOM_STATE = 10  # same split as the course, so results are comparable

# The custom property valued at the end of the notebook. Any feature not
# listed here keeps the dataset average.
CUSTOM_PROPERTY = {
    "CHAS": 1,  # next to the river
    "RM": 8,  # rooms
    "PTRATIO": 20,  # students per teacher
    "DIS": 5,  # distance to employment centres
}
CUSTOM_NOX_QUANTILE = 0.75  # high pollution
CUSTOM_LSTAT_QUANTILE = 0.25  # low poverty
