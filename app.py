import os
from datetime import date, timedelta
from functools import wraps
from pathlib import Path

import click
from dotenv import load_dotenv
from flask import (
    Flask, flash, redirect, render_template, request, session, url_for,
)
from flask_wtf.csrf import CSRFError, CSRFProtect
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import check_password_hash

from database import db
from forms import LoginForm
from layanan_tugas import LayananTugas, TugasTidakDitemukan
from model import Tugas
from penyimpanan_tugas import PenyimpananDatabase


ROOT = Path(__file__).resolve().parent
csrf = CSRFProtect()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get('authenticated'):
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped


def create_app(test_config=None, penyimpanan=None):
    load_dotenv(ROOT / '.env', override=False)
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.getenv('SECRET_KEY'),
        ADMIN_USERNAME=os.getenv('ADMIN_USERNAME'),
        ADMIN_PASSWORD_HASH=os.getenv('ADMIN_PASSWORD_HASH'),
        SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL', 'sqlite:///tugas.db'),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE='Lax',
        SESSION_COOKIE_SECURE=os.getenv('APP_ENV') == 'production',
        PERMANENT_SESSION_LIFETIME=timedelta(hours=2),
    )
    if test_config:
        app.config.update(test_config)
    if len(app.config.get('SECRET_KEY') or '') < 32:
        raise RuntimeError('Jalankan python configure.py terlebih dahulu.')
    if not app.config['ADMIN_USERNAME'] or not app.config['ADMIN_PASSWORD_HASH']:
        raise RuntimeError('Konfigurasi akun admin belum lengkap.')

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    db.init_app(app)
    csrf.init_app(app)

    # Penyimpanan diberikan dari luar agar layanan mudah diganti dan diuji.
    if penyimpanan is None:
        penyimpanan = PenyimpananDatabase()
    layanan = LayananTugas(penyimpanan)
    app.extensions['layanan_tugas'] = layanan

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if session.get('authenticated'):
            return redirect(url_for('landing'))
        form = LoginForm()
        if form.validate_on_submit():
            password_benar = check_password_hash(
                app.config['ADMIN_PASSWORD_HASH'], form.password.data
            )
            if form.username.data == app.config['ADMIN_USERNAME'] and password_benar:
                session.clear()
                session['authenticated'] = True
                session.permanent = True
                return redirect(url_for('landing'))
            flash('Username atau password salah.', 'error')
        elif form.is_submitted():
            flash('Username dan password wajib diisi sesuai batas panjangnya.', 'error')
        return render_template('login.html', form=form)

    @app.post('/logout')
    @login_required
    def logout():
        session.clear()
        return redirect(url_for('login'))

    @app.get('/')
    @login_required
    def landing():
        ringkasan = layanan.ringkasan()
        return render_template(
            'landing.html', jumlah_tugas=ringkasan['total_tugas'],
            tugas_terdekat=layanan.tugas_terdekat(), tanggal_hari_ini=date.today(),
        )

    @app.get('/daftar-tugas')
    @login_required
    def daftar_tugas_halaman():
        cari = request.args.get('cari', '').strip()
        filter_tugas = request.args.get('filter_tugas', '')
        return render_template(
            'daftar_tugas.html', daftar_tugas=layanan.daftar(cari, filter_tugas),
            cari=cari, filter_tugas=filter_tugas, tanggal_hari_ini=date.today(),
        )

    @app.route('/tugas', methods=['GET', 'POST'])
    @login_required
    def beranda():
        if request.method == 'POST':
            try:
                layanan.tambah(
                    judul=request.form.get('judul', ''),
                    deskripsi=request.form.get('deskripsi', ''),
                    deadline=request.form.get('deadline', ''),
                    prioritas=request.form.get('prioritas', 'sedang'),
                )
            except ValueError as error:
                flash(str(error), 'error')
            else:
                flash('Tugas berhasil ditambahkan.', 'success')
            return redirect(url_for('beranda'))

        cari = request.args.get('cari', '').strip()
        filter_tugas = request.args.get('filter_tugas', '')
        return render_template(
            'index.html', daftar_tugas=layanan.daftar(cari, filter_tugas),
            cari=cari, filter_tugas=filter_tugas, tanggal_hari_ini=date.today(),
            **layanan.ringkasan(),
        )

    @app.route('/edit/<int:id>', methods=['GET', 'POST'])
    @login_required
    def edit_tugas(id):
        tugas = layanan.ambil(id)
        if request.method == 'POST':
            try:
                layanan.ubah(
                    id, judul=request.form.get('judul', ''),
                    deskripsi=request.form.get('deskripsi', ''),
                    deadline=request.form.get('deadline', ''),
                    prioritas=request.form.get('prioritas', 'sedang'),
                    status=request.form.get('status', 'belum dikerjakan'),
                )
            except ValueError as error:
                flash(str(error), 'error')
                return redirect(url_for('edit_tugas', id=id))
            flash('Tugas berhasil diperbarui.', 'success')
            return redirect(url_for('beranda'))
        return render_template('edit.html', tugas=tugas)

    @app.post('/selesai/<int:id>')
    @login_required
    def tandai_selesai(id):
        layanan.tandai_selesai(id)
        flash('Tugas berhasil ditandai selesai.', 'success')
        return redirect(url_for('beranda'))

    @app.route('/hapus/<int:id>', methods=['GET', 'POST'])
    @login_required
    def hapus_tugas(id):
        tugas = layanan.ambil(id)
        if request.method == 'POST':
            layanan.hapus(id)
            flash('Tugas berhasil dihapus.', 'success')
            return redirect(url_for('beranda'))
        return render_template('hapus.html', tugas=tugas)

    @app.cli.command('init-db')
    def init_db():
        db.create_all()
        click.echo('Tabel tugas siap. Data yang ada tidak dihapus.')

    @app.cli.command('seed-demo')
    def seed_demo():
        if penyimpanan.semua():
            raise click.ClickException('Seed hanya untuk database kosong.')
        hari_ini = date.today()
        contoh = [
            Tugas(judul='Latihan class dan object', deskripsi='Buat class Mahasiswa.',
                  deadline=hari_ini + timedelta(days=7), prioritas='sedang',
                  status='belum dikerjakan'),
            Tugas(judul='Laporan praktikum PBO', deskripsi='Lengkapi hasil praktikum.',
                  deadline=hari_ini - timedelta(days=3), prioritas='tinggi',
                  status='sedang dikerjakan'),
            Tugas(judul='Latihan enkapsulasi', deskripsi='Coba atribut dan property.',
                  deadline=hari_ini - timedelta(days=1), prioritas='rendah',
                  status='selesai'),
        ]
        # Ketiga contoh disimpan dalam satu transaksi.
        db.session.add_all(contoh)
        db.session.commit()
        click.echo('Tiga tugas contoh berhasil dibuat.')

    @app.errorhandler(TugasTidakDitemukan)
    def tugas_tidak_ditemukan(error):
        return render_template('error.html', pesan=str(error)), 404

    @app.errorhandler(ValueError)
    def input_tidak_valid(error):
        return render_template('error.html', pesan=str(error)), 400

    @app.errorhandler(CSRFError)
    def csrf_error(error):
        return render_template('error.html', pesan='Muat ulang form lalu coba lagi.'), 400

    @app.errorhandler(404)
    def halaman_tidak_ditemukan(error):
        return render_template('error.html', pesan='Halaman tidak ditemukan.'), 404

    @app.errorhandler(SQLAlchemyError)
    def database_error(error):
        db.session.rollback()
        app.logger.error('Database error: %s', type(error).__name__)
        return render_template('error.html', pesan='Database belum dapat diakses.'), 500

    return app


app = create_app()


if __name__ == '__main__':
    app.run(debug=os.getenv('APP_ENV', 'development') == 'development')
