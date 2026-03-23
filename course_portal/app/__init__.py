from __future__ import annotations

import time
from pathlib import Path

from flask import Flask, g, request

from .config import Config
from .extensions import db
from .routes import register_blueprints


def create_app(config_object: type[Config] = Config) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_object)

    instance_path = Path(app.instance_path)
    instance_path.mkdir(parents=True, exist_ok=True)

    db.init_app(app)

    with app.app_context():
        from . import models  # noqa: F401

    register_blueprints(app)

    @app.before_request
    def _start_request_timer() -> None:
        g._request_started_at = time.perf_counter()
        print(f"[REQ-START] {request.method} {request.path}")

    @app.after_request
    def _log_request_timing(response):
        started_at = getattr(g, "_request_started_at", None)
        if started_at is not None:
            elapsed = time.perf_counter() - started_at
            print(f"[REQ-END] {request.method} {request.path} -> {response.status_code} in {elapsed:.4f}s")
        return response

    @app.teardown_request
    def _log_request_exception(error) -> None:
        if error is not None:
            print(f"[REQ-ERROR] {request.method} {request.path} :: {error!r}")

    @app.get("/health")
    def health_check() -> dict[str, str]:
        return {"status": "ok"}

    return app