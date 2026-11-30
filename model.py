from database import db


class Tugas(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    judul = db.Column(db.String(100), nullable=False)
    deskripsi = db.Column(db.Text)
    deadline = db.Column(db.Date)
    prioritas = db.Column(db.String(20), default="sedang")
    status = db.Column(
        db.String(30),
        default="belum dikerjakan"
    )
