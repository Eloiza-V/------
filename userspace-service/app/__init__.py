from flask import Flask, jsonify
from flask_cors import CORS


def create_app():
    app = Flask(__name__)
    CORS(app, origins="*",
         methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
         allow_headers=["Content-Type", "Authorization", "X-Requested-With", "Accept"])

    @app.route("/health")
    def health():
        return jsonify({"status": "ok", "service": "userspace-service"}), 200

    return app
