
# k-Anonymity Query Release System for Tabular Data

This project is a **simple web-based k-anonymity-aware query system** for **tabular datasets** (e.g., your *hospital* and *students* datasets).

Users can:
- Select a dataset (hospital / students),
- Specify a **k** value (minimum anonymity group size),
- Optionally filter records (e.g., `AgeGroup = 20-29`),
- Run aggregate queries (COUNT or AVG),
- Get results **only if** the group size ≥ k — otherwise the result is **suppressed** to protect privacy.

---

## 🧱 Project Structure

```bash
k_anonymity_query_system/
├── app.py
├── requirements.txt
├── README.md
├── kanon/
│   ├── __init__.py
│   ├── config.py
│   ├── dataset_loader.py
│   ├── anonymizer.py
│   └── query_engine.py
├── templates/
│   ├── index.html
│   └── result.html
├── static/
│   └── style.css
└── data/
    ├── hospital.csv      # your hospital dataset
    └── students.csv      # your student dataset
```
---

## 📁 File-by-File Overview

### 1. `app.py`

* **What it is:** Main Flask application entry point.
* **Uses:**

  * `Flask`, `render_template`, `request` from `flask`
  * `run_query`, `QuerySuppressedError`, `QueryError` from `kanon.query_engine`
  * `AVAILABLE_DATASETS` from `kanon.config`
* **What it does:**

  * Exposes the root route `/` (both GET and POST).
  * Renders the **query form UI** (`templates/index.html`).
  * Reads user inputs:

    * dataset name
    * k value
    * filter column/value
    * aggregation function (COUNT/AVG)
    * aggregation column
  * Calls `run_query(...)` to execute a k-anonymity-aware query.
  * Handles three outcomes:

    * Valid result → shows result section.
    * Suppressed due to k-anonymity → shows warning.
    * Error in query (invalid column, invalid k, etc.) → shows error message.
  * Runs the Flask app (you can set port in `app.run()`).

---

### 2. `requirements.txt`

* **What it is:** Python dependencies.
* **What it does:** Ensures the correct packages are installed.

Contents:

```txt
Flask==3.0.0
pandas==2.2.2
```

---

### 3. `kanon/` Package

This folder contains all the core **logic** for datasets, k-anonymity, and querying.

#### 3.1 `kanon/__init__.py`

* **What it is:** Makes `kanon` a Python package.
* **What it does:** Currently empty; exists so other files can import `kanon.*`.

#### 3.2 `kanon/config.py`

* **What it is:** Central **configuration** for datasets.
* **Uses:** `os` for path handling.
* **What it does:**

  * Computes base directory and `DATA_DIR`.

  * Defines `AVAILABLE_DATASETS`, a dictionary like:

    ```python
    AVAILABLE_DATASETS = {
        "hospital": {
            "label": "Hospital Dataset",
            "path": ".../data/hospital.csv",
            "quasi_identifiers": ["AgeGroup", "ZipCode3", "Gender"],
        },
        "students": {
            "label": "Student Dataset",
            "path": ".../data/students.csv",
            "quasi_identifiers": ["AgeGroup", "Program", "Gender"],
        },
    }
    ```

  * You can:

    * Adjust dataset names,
    * Change file paths,
    * Modify `quasi_identifiers` to match your real schema.

> Note: `quasi_identifiers` are provided for potential full-dataset k-anonymity checks, but the basic query suppression uses group size only.

---

#### 3.3 `kanon/dataset_loader.py`

* **What it is:** Responsible for **loading CSV data**.
* **Uses:**

  * `pandas` for `read_csv`
  * `AVAILABLE_DATASETS` from `kanon.config`
* **Key parts:**

  * `DatasetNotFoundError` – custom exception if dataset is missing.
  * `load_dataset(dataset_name: str) -> pd.DataFrame`

    * Looks up dataset info in `AVAILABLE_DATASETS`.
    * Verifies the CSV file exists.
    * Loads the CSV into a `pandas.DataFrame`.
* **What it does:**

  * Abstracts away the path handling and CSV loading.
  * Used by `kanon.query_engine.run_query`.

---

#### 3.4 `kanon/anonymizer.py`

* **What it is:** k-anonymity utilities.
* **Uses:** `pandas`, `List` from `typing`.
* **Key parts:**

  * `KAnonymityViolation` – exception raised when group size < k.
  * `check_dataset_k_anonymity(df, quasi_identifiers, k) -> bool`

    * Optional helper to check if **entire dataset** is k-anonymous with respect to specified quasi-identifiers.
  * `enforce_k_on_query_result(df_filtered, k)`

    * Checks if `len(df_filtered) >= k`.
    * If not, raises `KAnonymityViolation`.
* **What it does:**

  * Encapsulates the **anonymity policy**: any query result with fewer than k rows is not allowed.

---

#### 3.5 `kanon/query_engine.py`

* **What it is:** The **core query engine** that integrates:

  * dataset loading,
  * filtering,
  * k-anonymity enforcement,
  * aggregation.

* **Uses:**

  * `dataclasses.dataclass`
  * `pandas`
  * `is_numeric_dtype` from `pandas.api.types`
  * `load_dataset` and `DatasetNotFoundError` from `kanon.dataset_loader`
  * `AVAILABLE_DATASETS` from `kanon.config`
  * `enforce_k_on_query_result`, `KAnonymityViolation` from `kanon.anonymizer`

* **Key classes / functions:**

  * `QuerySuppressedError`
    Raised when a query is suppressed due to k-anonymity.

  * `QueryError`
    Raised for invalid input / query configuration (e.g., bad column name).

  * `@dataclass QueryResult`
    Contains:

    * `dataset_name`, `k`
    * filter column & value
    * `agg_function`, `agg_column`
    * `group_size` (rows in filtered group)
    * `value` (aggregation result as float)

  * `_apply_filter(df, column, value) -> DataFrame`

    * If no column or value → returns original `df`.
    * Else applies `df[column] == value` (with basic type casting for numeric columns).
    * Raises `QueryError` if column doesn’t exist or value type is invalid.

  * `_aggregate(df, agg_function, agg_column) -> float`

    * Supported:

      * `"count"` → number of rows
      * `"avg"` → mean of a given numeric column
    * Validates `agg_column` and datatype for `"avg"`.

  * `run_query(dataset_name, k, filter_column, filter_value, agg_function, agg_column) -> QueryResult`

    * Main pipeline:

      1. Load dataset.
      2. Apply filter with `_apply_filter`.
      3. Enforce k-anonymity via `enforce_k_on_query_result`.
      4. Aggregate using `_aggregate`.
      5. Returns a `QueryResult` object.

* **What it does overall:**

  * Provides a **safe query interface** used by `app.py`, implementing k-anonymity at query level.

---

### 4. `templates/` (Flask Jinja HTML Templates)

#### 4.1 `templates/index.html`

* **What it is:** Main UI page.
* **Uses:**

  * Jinja2 templating (`{{ ... }}`, `{% ... %}`)
  * Data passed from `app.py`:

    * `datasets`
    * `result`
    * `error`
    * `suppressed`
* **What it does:**

  * Renders an HTML form for:

    * Selecting dataset (`hospital`, `students`, etc.)
    * Entering `k`
    * Optional filters: `filter_column`, `filter_value`
    * Aggregation: `count` or `avg`
    * Aggregation column for `avg`
  * Displays:

    * Any error messages.
    * Suppression message if result is hidden due to k-anonymity.
    * Result card with:

      * Dataset
      * k
      * Filter used
      * Group size
      * Aggregation function and value

#### 4.2 `templates/result.html` (optional)

* **What it is:** A separate result page template (not strictly necessary).
* **Note:** The current `app.py` returns everything via `index.html` only.
* **Purpose:**

  * Available if you later want to redirect to a dedicated result page.
  * Contains a minimal layout to display result/error/suppression and a back link.

---

### 5. `static/style.css`

* **What it is:** Simple stylesheet for basic styling.
* **What it does:**

  * Styles body, container, headings, form fields, buttons.
  * Adds basic alerts for error/suppression.
  * Styles a “card” for query results.

You can extend this file for better UI/UX.

---

### 6. `data/`

#### 6.1 `data/hospital.csv`

* **What it is:** Your hospital dataset in CSV format.
* **What it does:**

  * Serves as a tabular data source for queries.
* **Notes:**

  * Should have a header row with column names.
  * Column names should match what you type in the form (e.g., `AgeGroup`, `ZipCode3`, `Gender`, `LengthOfStay`, etc.).

#### 6.2 `data/students.csv`

* Same as above, but for student data.
* Example columns: `AgeGroup`, `Program`, `Gender`, `GPA`, etc.

---

## 🧰 Tech Stack

* **Language:** Python 3.x
* **Web Framework:** Flask
* **Data Handling:** pandas
* **Templating:** Jinja2 (via Flask templates)
* **Frontend:**

  * HTML5
  * CSS (no JS required for core functionality)

---

## ▶️ How to Run the Project (Step by Step)

### 1. Clone / create the project folder

If you haven’t already:

```bash
cd /path/to/your/projects
mkdir k_anonymity_query_system
cd k_anonymity_query_system
# (Put all files here as per the structure)
```

Ensure the final structure matches:

```bash
k_anonymity_query_system/
├── app.py
├── requirements.txt
├── README.md
├── kanon/
├── templates/
├── static/
└── data/
```

---

### 2. Create and activate a virtual environment (recommended)

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell):**

```bash
python -m venv venv
venv\Scripts\Activate
```

---

### 3. Install dependencies

From inside your project folder:

```bash
pip install -r requirements.txt
```

---

### 4. Place your datasets

Put your CSV files here:

```bash
k_anonymity_query_system/
└── data/
    ├── hospital.csv
    └── students.csv
```

Make sure:

* They are valid CSVs.
* Column names match what you will type in the web form.
* If you adjust paths or names, update `kanon/config.py`.

---

### 5. (Optional) Adjust dataset config

Open:

```bash
kanon/config.py
```

Update `AVAILABLE_DATASETS` if needed:

* Change `label` if you want a different display name.
* Change `path` if your files have different names.
* Change `quasi_identifiers` to reflect your schema (if using global k-anonymity checks later).

---

### 6. Run the Flask app

From the project root:

```bash
python3 app.py
```

By default, it attempts to run on **port 5000**.

If you see an error like:

> Port 5000 is in use

You can change the port in `app.py`:

```python
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
```

Then run again:

```bash
python3 app.py
```

---

### 7. Open the app in your browser

* If using default port:

  👉 `http://127.0.0.1:5000`

* If you changed it to `5001`:

  👉 `http://127.0.0.1:5001`

---

### 8. Use the interface

1. Select **Dataset** (`Hospital Dataset`, `Student Dataset`, etc.).
2. Set **k** (e.g., `3`, `5`, etc.).
3. (Optional) Add a **filter**:

   * Filter column: e.g., `AgeGroup`
   * Filter value: e.g., `20-29`
4. Choose **Aggregation function**:

   * `COUNT` → returns number of rows
   * `AVG` → returns average of a numeric column
5. If using `AVG`, specify the **Aggregation column** (e.g., `LengthOfStay`, `GPA`).
6. Click **Run Query**.

**Outcomes:**

* ✅ If group size ≥ k → You see:

  * group size
  * aggregation value
* ⚠️ If group size < k → You see:

  * “Result was suppressed because the group size is below k”
* ❌ If something is invalid:

  * error message (e.g., missing column, invalid k, type mismatch)

---

## ✅ Summary

This project demonstrates a **k-anonymity-inspired query release mechanism** where:

* Only aggregated results over groups of size ≥ k are released.
* Smaller groups trigger suppression to prevent potential re-identification.
* The system is modular:

  * `kanon/` handles logic (datasets, k-anonymity, queries).
  * `app.py` exposes everything via a simple web UI.
  * `templates/` and `static/` handle presentation.

