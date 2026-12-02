from extensions import db
from models import AktivitasSistem


def catat_aktivitas(user, aktivitas, detail=None):
    """Mencatat aktivitas sistem tanpa membatalkan transaksi bila gagal."""
    id_user = getattr(user, "id_user", None) if user else None
    entri = AktivitasSistem(
        id_user=id_user,
        aktivitas=aktivitas[:200],
        detail=detail,
    )
    db.session.add(entri)
    return entri
