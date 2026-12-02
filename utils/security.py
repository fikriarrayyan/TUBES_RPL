from secrets import compare_digest, token_urlsafe

from flask import abort, request, session


def generate_csrf_token():
    """Menghasilkan dan menyimpan token CSRF per sesi."""
    if "_csrf_token" not in session:
        session["_csrf_token"] = token_urlsafe(32)
    return session["_csrf_token"]


def validate_csrf_token():
    """Memvalidasi token CSRF pada permintaan POST."""
    token_form = request.form.get("csrf_token", "")
    token_session = session.get("_csrf_token", "")
    if not token_form or not token_session:
        abort(400)
    if not compare_digest(
        token_form.encode("utf-8"),
        token_session.encode("utf-8"),
    ):
        abort(400)
