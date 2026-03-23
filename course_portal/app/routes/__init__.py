from __future__ import annotations

from flask import render_template, render_template_string
from jinja2 import TemplateNotFound

BASE_STUB_TEMPLATE = """
<!doctype html>
<html lang="vi">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>{{ title }}</title>
  </head>
  <body>
    <h1>{{ title }}</h1>
    {% if subtitle %}<p>{{ subtitle }}</p>{% endif %}
    {{ content|safe }}
  </body>
</html>
"""


def render_template_or_stub(
    template_name: str,
    *,
    title: str,
    subtitle: str = "",
    content: str = "",
    **context,
):
    try:
        return render_template(
            template_name,
            title=title,
            subtitle=subtitle,
            content=content,
            **context,
        )
    except TemplateNotFound:
        return render_template_string(
            BASE_STUB_TEMPLATE,
            title=title,
            subtitle=subtitle,
            content=content,
            **context,
        )


from .public_routes import public_bp  # noqa: E402
from .admin_routes import admin_bp  # noqa: E402
from .api_routes import api_bp  # noqa: E402


def register_blueprints(app) -> None:
    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)
