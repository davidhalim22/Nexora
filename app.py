import os

from flask import Flask, jsonify, render_template, request

from interpreter import run

app = Flask(__name__)
EXAMPLES_DIR = os.path.join(os.path.dirname(__file__), "examples")
MAX_SOURCE_CHARS = 200_000


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/examples")
def examples():
    items = []
    for name in sorted(os.listdir(EXAMPLES_DIR)):
        if name.endswith(".nex"):
            with open(os.path.join(EXAMPLES_DIR, name), encoding="utf-8") as fh:
                items.append({"name": name[:-4], "code": fh.read()})
    return jsonify(items)


@app.post("/api/run")
def api_run():
    data = request.get_json(silent=True) or {}
    code = data.get("code", "")
    if not isinstance(code, str):
        return jsonify({"error": "'code' must be a string"}), 400
    if len(code) > MAX_SOURCE_CHARS:
        return jsonify({"error": "Program too large"}), 413
    return jsonify(run(code))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)