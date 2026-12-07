from database import db
from layanan_tugas import PenyimpananTugas
from model import Tugas


class PenyimpananDatabase(PenyimpananTugas):
    """Implementasi penyimpanan menggunakan SQLAlchemy."""

    def semua(self):
        query = db.select(Tugas).order_by(Tugas.id)
        return db.session.execute(query).scalars().all()

    def ambil(self, id_tugas):
        return db.session.get(Tugas, id_tugas)

    def tambah(self, data):
        tugas = Tugas(**data)
        db.session.add(tugas)
        db.session.commit()
        return tugas

    def ubah(self, tugas, data):
        tugas.judul = data['judul']
        tugas.deskripsi = data['deskripsi']
        tugas.deadline = data['deadline']
        tugas.prioritas = data['prioritas']
        tugas.status = data['status']
        db.session.commit()
        return tugas

    def hapus(self, tugas):
        db.session.delete(tugas)
        db.session.commit()
