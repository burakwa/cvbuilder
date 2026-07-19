from flask import Flask


def create_app():
    app = Flask(__name__, template_folder="templates")
    from app.controllers.cv_routes import cv_bp

    app.register_blueprint(cv_bp)
    return app
