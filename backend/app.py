import os
import sys
from flask import Flask, send_from_directory
from flask_cors import CORS

# Add backend dir to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from routes.auth import auth_bp
from routes.session import session_bp
from routes.attendance import attendance_bp

app = Flask(
    __name__,
    static_folder=os.path.join(os.path.dirname(__file__), "..", "frontend"),
    static_url_path="",
)
CORS(app)

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(session_bp)
app.register_blueprint(attendance_bp)


# Serve frontend files
@app.route("/")
def serve_index():
    return send_from_directory(app.static_folder, "index.html")


@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory(app.static_folder, path)


if __name__ == "__main__":
    print("=" * 50)
    print("  AttendX Server Running on http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host="0.0.0.0", port=5000)
