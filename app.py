"""Flask web interface for student exam score prediction."""

import os

from flask import Flask, render_template, request

from src.pipeline.predict_pipeline import CustomData, PredictPipeline, parse_score

application = Flask(__name__, template_folder="template")
app = application


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/predictdata", methods=["GET", "POST"])
def predict_datapoint():
    if request.method == "GET":
        return render_template("home.html")

    try:
        data = CustomData(
            gender=request.form.get("gender"),
            race_ethnicity=request.form.get("ethnicity"),
            parental_level_of_education=request.form.get("parental_level_of_education"),
            lunch=request.form.get("lunch"),
            test_preparation_course=request.form.get("test_preparation_course"),
            reading_score=parse_score(request.form.get("reading_score"), "reading_score"),
            writing_score=parse_score(request.form.get("writing_score"), "writing_score"),
        )
    except ValueError as exc:
        return render_template("home.html", error_message=str(exc)), 400

    pred_df = data.get_data_as_data_frame()
    predict_pipeline = PredictPipeline()
    results = predict_pipeline.predict(pred_df)
    return render_template("home.html", results=results[0])


if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "8080"))
    debug = os.environ.get("FLASK_DEBUG", "0").strip().lower() in {"1", "true", "yes"}
    app.run(port=port, host=host, debug=debug)
