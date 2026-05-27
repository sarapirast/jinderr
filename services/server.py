from flask import Flask, jsonify, send_from_directory
from pathlib import Path
from job_fetcher.job_fetcher import lambda_handler

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parents[1]
FRONTEND_DIR = BASE_DIR / "frontend"

@app.get("/jobs")
def get_jobs():
    result = lambda_handler({}, None)
    return jsonify(result)

@app.get("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")

if __name__ == "__main__":
    app.run(host="localhost", port=8000, debug=True)
