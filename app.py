"""app.py - the Nexora web application.

What this file does:
    Connects the Nexora interpreter to a Flask web server. It provides the
    web interface, supplies the available example programs, and receives
    source code from the browser for compilation and execution.

How it works:
    The browser sends requests to the API endpoints. The Flask application
    processes those requests and uses interpreter.run() to execute Nexora
    programs. Results are returned to the browser as JSON.

Used by: the web browser through the routes defined in this file.
"""
import os

from flask import Flask, jsonify, render_template, request

from interpreter import run

# Create the Flask application and locate the examples directory.
app = Flask(__name__)
EXAMPLES_DIR = os.path.join(os.path.dirname(__file__), "examples")

# Prevent the server from accepting excessively large source programs.
MAX_SOURCE_CHARS = 200_000


@app.get("/")
def index():
    """Serve the main Nexora Workbench page."""
    return render_template("index.html")


@app.get("/api/examples")
def examples():
    """Return all .nex example programs so the browser can load them.

    Reads each example file from the examples directory and returns its
    filename and source code as a JSON list.
    """
    items = []
    for name in sorted(os.listdir(EXAMPLES_DIR)):
        if name.endswith(".nex"):
            with open(os.path.join(EXAMPLES_DIR, name), encoding="utf-8") as fh:
                items.append({"name": name[:-4], "code": fh.read()})
    return jsonify(items)


@app.post("/api/run")
def api_run():
    """Compile and execute source code submitted by the browser.

    Reads the code from the JSON request, validates its type and size,
    passes it to interpreter.run(), and returns the complete result as JSON.
    """
    data = request.get_json(silent=True) or {}
    code = data.get("code", "")

    # Validate the submitted source before passing it to the interpreter.
    if not isinstance(code, str):
        return jsonify({"error": "'code' must be a string"}), 400
    if len(code) > MAX_SOURCE_CHARS:
        return jsonify({"error": "Program too large"}), 413

    return jsonify(run(code))


if __name__ == "__main__":
    # Start the local development server.
    # debug=False keeps Flask's interactive debugger disabled.
    app.run(host="127.0.0.1", port=5000, debug=False)