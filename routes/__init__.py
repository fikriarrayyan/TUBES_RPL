from .konsultasi import konsultasi_bp
from .notifikasi import notifikasi_bp
from .riwayat import riwayat_bp


def register_blueprints(app):
    app.register_blueprint(konsultasi_bp)
    app.register_blueprint(notifikasi_bp)
    app.register_blueprint(riwayat_bp)