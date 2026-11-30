
from flask import Flask, render_template, request, redirect, flash
from datetime import datetime, date
from sqlalchemy import or_
from database import db
from model import Tugas

app = Flask(__name__)

app.config["SECRET_KEY"] = "manajemen-tugas"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tugas.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

with app.app_context():
    db.create_all()


# HALAMAN UTAMA
@app.route("/", methods=["GET", "POST"])
def beranda():

    # TAMBAH TUGAS
    if request.method == "POST":

        judul = request.form.get("judul", "").strip()
        deskripsi = request.form.get("deskripsi", "").strip()
        deadline_input = request.form.get("deadline", "")
        prioritas = request.form.get("prioritas", "sedang")

        if not judul:
            flash("Judul tugas harus diisi.", "error")
            return redirect("/")

        deadline = None

        if deadline_input:
            try:
                deadline = datetime.strptime(
                    deadline_input, "%Y-%m-%d"
                ).date()
            except ValueError:
                flash("Format deadline tidak valid.", "error")
                return redirect("/")

        tugas_baru = Tugas(
            judul=judul,
            deskripsi=deskripsi,
            deadline=deadline,
            prioritas=prioritas
        )

        db.session.add(tugas_baru)
        db.session.commit()

        flash("Tugas berhasil ditambahkan.", "success")
        return redirect("/")


    # MENGAMBIL PARAMETER FILTER DAN PENCARIAN
    filter_tugas = request.args.get("filter_tugas", "")
    cari = request.args.get("cari", "").strip()

    query = Tugas.query


    # FILTER BERDASARKAN PILIHAN
    if filter_tugas == "belum_dikerjakan":
        query = query.filter_by(status="belum dikerjakan")

    elif filter_tugas == "sedang_dikerjakan":
        query = query.filter_by(status="sedang dikerjakan")

    elif filter_tugas == "selesai":
        query = query.filter_by(status="selesai")

    elif filter_tugas == "prioritas_rendah":
        query = query.filter_by(prioritas="rendah")

    elif filter_tugas == "prioritas_tinggi":
        query = query.filter_by(prioritas="tinggi")

    elif filter_tugas == "terlambat":
        query = query.filter(
            Tugas.deadline < date.today(),
            Tugas.status != "selesai"
        )


    # PENCARIAN JUDUL ATAU DESKRIPSI
    if cari:
        query = query.filter(
            or_(
                Tugas.judul.ilike(f"%{cari}%"),
                Tugas.deskripsi.ilike(f"%{cari}%")
            )
        )


    # MENGURUTKAN TUGAS BERDASARKAN DEADLINE
    daftar_tugas = query.order_by(
        Tugas.deadline.is_(None),
        Tugas.deadline.asc()
    ).all()


    # MENGHITUNG RINGKASAN TUGAS
    total_tugas = Tugas.query.count()

    tugas_belum_selesai = Tugas.query.filter_by(
        status="belum dikerjakan"
    ).count()

    tugas_sedang_dikerjakan = Tugas.query.filter_by(
        status="sedang dikerjakan"
    ).count()

    tugas_selesai = Tugas.query.filter_by(
        status="selesai"
    ).count()

    tugas_terlambat = Tugas.query.filter(
        Tugas.deadline < date.today(),
        Tugas.status != "selesai"
    ).count()


    return render_template(
        "index.html",
        daftar_tugas=daftar_tugas,
        total_tugas=total_tugas,
        tugas_belum_selesai=tugas_belum_selesai,
        tugas_sedang_dikerjakan=tugas_sedang_dikerjakan,
        tugas_selesai=tugas_selesai,
        tugas_terlambat=tugas_terlambat,
        tanggal_hari_ini=date.today(),
        filter_tugas=filter_tugas,
        cari=cari
    )


# HAPUS TUGAS
@app.route("/hapus/<int:id>", methods=["POST"])
def hapus_tugas(id):

    tugas = Tugas.query.get_or_404(id)

    db.session.delete(tugas)
    db.session.commit()

    flash("Tugas berhasil dihapus.", "success")

    return redirect("/")


# EDIT TUGAS
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_tugas(id):

    tugas = Tugas.query.get_or_404(id)

    if request.method == "POST":

        judul = request.form.get("judul", "").strip()
        deskripsi = request.form.get("deskripsi", "").strip()
        deadline_input = request.form.get("deadline", "")
        prioritas = request.form.get("prioritas", "sedang")
        status = request.form.get("status", "belum dikerjakan")

        if not judul:
            flash("Judul tugas harus diisi.", "error")
            return redirect(f"/edit/{id}")

        deadline = None

        if deadline_input:
            try:
                deadline = datetime.strptime(
                    deadline_input, "%Y-%m-%d"
                ).date()
            except ValueError:
                flash("Format deadline tidak valid.", "error")
                return redirect(f"/edit/{id}")

        tugas.judul = judul
        tugas.deskripsi = deskripsi
        tugas.deadline = deadline
        tugas.prioritas = prioritas
        tugas.status = status

        db.session.commit()

        flash("Tugas berhasil diperbarui.", "success")

        return redirect("/")

    return render_template("edit.html", tugas=tugas)


if __name__ == "__main__":
    app.run(debug=True)
