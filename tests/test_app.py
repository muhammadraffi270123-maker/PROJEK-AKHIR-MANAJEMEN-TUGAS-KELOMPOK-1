import re
from datetime import date, timedelta

import pytest
from werkzeug.security import generate_password_hash

from app import create_app
from database import db
from filter_tugas import FilterAtribut, FilterTugas, FilterTerlambat
from layanan_tugas import LayananTugas, PenyimpananTugas, TugasTidakDitemukan
from model import Tugas


PASSWORD = 'PasswordLatihan2026!'
PASSWORD_HASH = generate_password_hash(PASSWORD)


@pytest.fixture
def konfigurasi(tmp_path):
    return {
        'TESTING': True,
        'SECRET_KEY': 'kunci-pengujian-12345678901234567890',
        'ADMIN_USERNAME': 'mahasiswa',
        'ADMIN_PASSWORD_HASH': PASSWORD_HASH,
        'SESSION_COOKIE_SECURE': False,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///' + (tmp_path / 'test.db').as_posix(),
    }


@pytest.fixture
def app(konfigurasi):
    application = create_app(konfigurasi)
    result = application.test_cli_runner().invoke(args=['init-db'])
    assert result.exit_code == 0
    yield application
    with application.app_context():
        db.session.remove()
        db.engine.dispose()


@pytest.fixture
def client(app):
    return app.test_client()


def token(client, halaman):
    response = client.get(halaman)
    match = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', response.text)
    assert match is not None
    return match.group(1)


def login(client, password=PASSWORD):
    return client.post('/login', data={
        'username': 'mahasiswa', 'password': password,
        'csrf_token': token(client, '/login'),
    })


def tambah(client, **perubahan):
    data = {
        'judul': 'Latihan PBO', 'deskripsi': 'Buat class Mahasiswa',
        'deadline': date.today().isoformat(), 'prioritas': 'tinggi',
        'csrf_token': token(client, '/tugas'),
    }
    data.update(perubahan)
    return client.post('/tugas', data=data)


@pytest.mark.parametrize('alamat', ['/', '/tugas', '/daftar-tugas', '/edit/1', '/hapus/1'])
def test_halaman_wajib_login(client, alamat):
    response = client.get(alamat)
    assert response.status_code == 302
    assert response.headers['Location'] == '/login'


def test_login_salah_dan_logout(client):
    response = login(client, 'salah')
    assert 'Username atau password salah.' in response.text
    assert client.get('/tugas').status_code == 302
    assert login(client).headers['Location'] == '/'
    assert client.get('/login').headers['Location'] == '/'
    assert 'Mulai Kelola Tugas' in client.get('/').text
    response = client.post('/logout', data={'csrf_token': token(client, '/tugas')})
    assert response.headers['Location'] == '/login'
    assert client.get('/').status_code == 302


def test_crud_dengan_csrf_dan_halaman_konfirmasi(app, client):
    login(client)
    assert tambah(client).status_code == 302
    with app.app_context():
        tugas = db.session.execute(db.select(Tugas)).scalar_one()
        id_tugas = tugas.id
        assert tugas.status == 'belum dikerjakan'

    assert 'Latihan PBO' in client.get('/daftar-tugas').text
    response = client.post(f'/edit/{id_tugas}', data={
        'judul': 'Judul baru', 'deskripsi': 'Deskripsi baru', 'deadline': '',
        'prioritas': 'rendah', 'status': 'sedang dikerjakan',
        'csrf_token': token(client, f'/edit/{id_tugas}'),
    })
    assert response.status_code == 302
    with app.app_context():
        tugas = db.session.get(Tugas, id_tugas)
        assert tugas.judul == 'Judul baru'
        assert tugas.deadline is None

    response = client.get(f'/hapus/{id_tugas}')
    assert 'Batal' in response.text
    with app.app_context():
        assert db.session.get(Tugas, id_tugas) is not None
    response = client.post(f'/hapus/{id_tugas}', data={
        'csrf_token': token(client, f'/hapus/{id_tugas}'),
    })
    assert response.status_code == 302
    with app.app_context():
        assert db.session.get(Tugas, id_tugas) is None


@pytest.mark.parametrize('perubahan', [
    {'judul': '   '}, {'judul': 'x' * 101},
    {'deadline': '2026-02-30'}, {'deadline': 'asal'}, {'prioritas': 'asal'},
])
def test_input_tambah_salah_tidak_tersimpan(app, client, perubahan):
    login(client)
    response = tambah(client, **perubahan)
    assert response.status_code == 302
    with app.app_context():
        assert db.session.execute(db.select(Tugas)).first() is None


@pytest.mark.parametrize('perubahan', [
    {'judul': ''}, {'deadline': '2026-02-30'},
    {'prioritas': 'asal'}, {'status': 'asal'},
])
def test_edit_salah_mempertahankan_data_lama(app, client, perubahan):
    login(client)
    tambah(client)
    with app.app_context():
        id_tugas = db.session.execute(db.select(Tugas.id)).scalar_one()
    data = {
        'judul': 'Judul percobaan', 'deadline': '', 'prioritas': 'rendah',
        'status': 'selesai', 'csrf_token': token(client, f'/edit/{id_tugas}'),
    }
    data.update(perubahan)
    response = client.post(f'/edit/{id_tugas}', data=data)
    assert response.headers['Location'] == f'/edit/{id_tugas}'
    with app.app_context():
        tugas = db.session.get(Tugas, id_tugas)
        assert tugas.judul == 'Latihan PBO'
        assert tugas.status == 'belum dikerjakan'
        assert tugas.prioritas == 'tinggi'
        assert tugas.deadline == date.today()


def test_tandai_selesai_berulang(app, client):
    login(client)
    tambah(client, deadline=(date.today() - timedelta(days=1)).isoformat())
    with app.app_context():
        id_tugas = db.session.execute(db.select(Tugas.id)).scalar_one()
    csrf_token = token(client, '/tugas')
    for _ in range(2):
        response = client.post(f'/selesai/{id_tugas}', data={'csrf_token': csrf_token})
        assert response.status_code == 302
    with app.app_context():
        semua = db.session.execute(db.select(Tugas)).scalars().all()
        assert len(semua) == 1
        assert semua[0].status == 'selesai'
        assert app.extensions['layanan_tugas'].ringkasan()['tugas_terlambat'] == 0


@pytest.mark.parametrize('alamat', ['/tugas', '/selesai/1', '/hapus/1', '/logout'])
def test_post_tanpa_csrf_ditolak(client, alamat):
    login(client)
    assert client.post(alamat).status_code == 400


@pytest.mark.parametrize('alamat', ['/edit/999', '/hapus/999'])
def test_id_tidak_ditemukan(client, alamat):
    login(client)
    assert client.get(alamat).status_code == 404


def test_pencarian_filter_urutan_dan_ringkasan(app, client):
    runner = app.test_cli_runner()
    assert runner.invoke(args=['seed-demo']).exit_code == 0
    login(client)
    for halaman in ['/tugas', '/daftar-tugas']:
        response = client.get(halaman, query_string={
            'cari': 'LAPORAN', 'filter_tugas': 'terlambat',
        })
        assert 'Laporan praktikum PBO' in response.text
        assert 'Latihan class dan object' not in response.text
        assert client.get(halaman, query_string={'filter_tugas': 'asal'}).status_code == 400
    with app.app_context():
        layanan = app.extensions['layanan_tugas']
        assert layanan.ringkasan() == {
            'total_tugas': 3, 'tugas_belum_selesai': 1,
            'tugas_sedang_dikerjakan': 1, 'tugas_selesai': 1, 'tugas_terlambat': 1,
        }
        layanan.tambah('Tanpa deadline')
        assert layanan.daftar()[-1].judul == 'Tanpa deadline'
        assert layanan.tugas_terdekat().judul == 'Laporan praktikum PBO'


def test_judul_di_escape_dan_pencarian_literal(app, client):
    login(client)
    tambah(client, judul='<script>alert(1)</script>', deskripsi='Target 100%')
    response = client.get('/tugas')
    assert '<script>alert(1)</script>' not in response.text
    assert '&lt;script&gt;' in response.text
    with app.app_context():
        layanan = app.extensions['layanan_tugas']
        assert len(layanan.daftar(cari='%')) == 1
        assert layanan.daftar(cari='_') == []


def test_init_seed_dan_persistensi_setelah_aplikasi_dibuat_ulang(app, konfigurasi):
    runner = app.test_cli_runner()
    assert runner.invoke(args=['seed-demo']).exit_code == 0
    result = runner.invoke(args=['seed-demo'])
    assert result.exit_code != 0
    assert 'database kosong' in result.output
    assert runner.invoke(args=['init-db']).exit_code == 0

    aplikasi_baru = create_app(konfigurasi)
    with aplikasi_baru.app_context():
        semua = db.session.execute(db.select(Tugas)).scalars().all()
        assert len(semua) == 3
        db.session.remove()
        db.engine.dispose()


def test_factory_tidak_membuat_tabel_otomatis(konfigurasi):
    from sqlalchemy import inspect

    application = create_app(konfigurasi)
    with application.app_context():
        assert not inspect(db.engine).has_table('tugas')
        db.engine.dispose()


def test_data_lama_dengan_deskripsi_dan_deadline_kosong(app):
    with app.app_context():
        tugas = Tugas(judul='Tugas lama', prioritas='sedang', status='belum dikerjakan')
        db.session.add(tugas)
        db.session.commit()
        layanan = app.extensions['layanan_tugas']
        assert layanan.daftar(cari='lama')[0].id == tugas.id
        assert layanan.daftar(filter_tugas='terlambat') == []
        layanan.tandai_selesai(tugas.id)
        assert tugas.status == 'selesai'


@pytest.mark.parametrize('pilihan,hasil', [
    (FilterAtribut('prioritas', 'tinggi'), True),
    (FilterAtribut('status', 'selesai'), False),
    (FilterTerlambat(), True),
])
def test_filter_turunan_bisa_digunakan_melalui_kontrak_yang_sama(pilihan, hasil):
    tugas = Tugas(judul='Uji', deadline=date.today() - timedelta(days=1),
                  prioritas='tinggi', status='belum dikerjakan')
    assert isinstance(pilihan, FilterTugas)
    assert pilihan.cocok(tugas) is hasil


class PenyimpananDaftar(PenyimpananTugas):
    """Pengganti database untuk menguji ketergantungan layanan."""

    def __init__(self):
        self.data = []
        self.id_berikutnya = 1

    def semua(self):
        return self.data.copy()

    def ambil(self, id_tugas):
        for tugas in self.data:
            if tugas.id == id_tugas:
                return tugas
        return None

    def tambah(self, data):
        tugas = Tugas(id=self.id_berikutnya, **data)
        self.id_berikutnya += 1
        self.data.append(tugas)
        return tugas

    def ubah(self, tugas, data):
        for nama, nilai in data.items():
            setattr(tugas, nama, nilai)
        return tugas

    def hapus(self, tugas):
        self.data.remove(tugas)


def test_layanan_bisa_memakai_penyimpanan_pengganti():
    layanan = LayananTugas(PenyimpananDaftar())
    tugas = layanan.tambah('Latihan')
    layanan.ubah(tugas.id, 'Revisi', prioritas='tinggi')
    layanan.tandai_selesai(tugas.id)
    assert layanan.daftar(filter_tugas='selesai')[0].judul == 'Revisi'
    layanan.hapus(tugas.id)
    assert layanan.daftar() == []
    with pytest.raises(TugasTidakDitemukan):
        layanan.ambil(tugas.id)


def test_filter_baru_bisa_didaftarkan_tanpa_mengubah_layanan():
    class FilterTanpaDeadline(FilterTugas):
        def cocok(self, tugas):
            return tugas.deadline is None

    layanan = LayananTugas(PenyimpananDaftar())
    layanan.tambah('Tanpa deadline')
    layanan.tambah('Dengan deadline', deadline=date.today().isoformat())
    layanan.daftar_filter['tanpa_deadline'] = FilterTanpaDeadline()
    assert [t.judul for t in layanan.daftar(filter_tugas='tanpa_deadline')] == ['Tanpa deadline']


def test_factory_memakai_penyimpanan_yang_diberikan(konfigurasi):
    penyimpanan = PenyimpananDaftar()
    application = create_app(konfigurasi, penyimpanan=penyimpanan)
    client = application.test_client()
    login(client)
    assert tambah(client).status_code == 302
    assert penyimpanan.semua()[0].judul == 'Latihan PBO'
    assert 'Latihan PBO' in client.get('/daftar-tugas').text
