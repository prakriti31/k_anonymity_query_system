import os

# Base directory of the project
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = os.path.join(BASE_DIR, "data")

# Map dataset names (used in UI) to CSV paths and metadata.
AVAILABLE_DATASETS = {
    "hospital": {
        "label": "Hospital Dataset",
        "path": os.path.join(DATA_DIR, "hospital.csv"),
        # Example quasi-identifiers: adjust to your real column names
        "quasi_identifiers": ["AgeGroup", "ZipCode3", "Gender"],
    },
    "students": {
        "label": "Student Dataset",
        "path": os.path.join(DATA_DIR, "students.csv"),
        # Example quasi-identifiers: adjust to your real column names
        "quasi_identifiers": ["AgeGroup", "Program", "Gender"],
    },
}
