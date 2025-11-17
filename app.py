from flask import Flask, render_template, request
from kanon.query_engine import run_query, QuerySuppressedError, QueryError
from kanon.config import AVAILABLE_DATASETS

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None
    suppressed = False

    if request.method == "POST":
        dataset_name = request.form.get("dataset")
        k_value = request.form.get("k")
        filter_column = request.form.get("filter_column") or None
        filter_value = request.form.get("filter_value") or None
        agg_function = request.form.get("agg_function")
        agg_column = request.form.get("agg_column") or None

        try:
            k_int = int(k_value)
            if k_int < 1:
                raise ValueError("k must be >= 1")
        except Exception:
            error = "Invalid k value. Please enter a positive integer."
        else:
            try:
                result = run_query(
                    dataset_name=dataset_name,
                    k=k_int,
                    filter_column=filter_column,
                    filter_value=filter_value,
                    agg_function=agg_function,
                    agg_column=agg_column,
                )
            except QuerySuppressedError:
                suppressed = True
            except QueryError as qe:
                error = str(qe)
            except Exception as e:
                error = f"Unexpected error while running query: {e}"

    return render_template(
        "index.html",
        datasets=AVAILABLE_DATASETS,
        result=result,
        error=error,
        suppressed=suppressed,
    )


if __name__ == "__main__":
    # For development only
    app.run(host="0.0.0.0", port=5001, debug=True)
