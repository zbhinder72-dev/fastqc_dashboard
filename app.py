"""
app.py
------
Flask web server. The entry point of the application.

Two routes:
  GET  /          — serves the HTML page
  POST /api/parse — receives uploaded file, returns JSON
"""

import os
from flask import Flask, request, jsonify, render_template
from parser import parse_per_base_quality
from calculator import calculate_quality_metrics

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.route("/")
def index():
    """
    Serves the main HTML page.
    Flask looks for index.html inside the templates/ folder.
    """
    return render_template("index.html")


@app.route("/api/parse", methods=["POST"])
def parse():
    """
    Receives the uploaded fastqc_data.txt file from the browser.
    Runs it through parser.py then calculator.py.
    Returns the enriched data as JSON.

    Expected request: multipart/form-data with a file field named 'file'
    Returns: JSON array of position objects
    """

    # Check a file was actually sent
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded."}), 400

    file = request.files["file"]

    # Check the file has a name
    if file.filename == "":
        return jsonify({"error": "No file selected."}), 400

    # Save the file temporarily to disk
    filepath = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(filepath)

    # Parse then calculate
    try:
        parsed   = parse_per_base_quality(filepath)
        enriched = calculate_quality_metrics(parsed)
    except (FileNotFoundError, ValueError, KeyError) as e:
        return jsonify({"error": str(e)}), 422
    finally:
        # Always delete the uploaded file after processing
        if os.path.exists(filepath):
            os.remove(filepath)

    return jsonify(enriched)


if __name__ == "__main__":
    app.run(debug=True)