<div align="center">

# 📚 Sistem Manajemen Tugas

<img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1000&color=38BDF8&center=true&vCenter=true&width=650&lines=Atur+tugas%2C+atur+prioritas.;Pantau+deadline%2C+selesaikan+target.;Dari+browser+atau+terminal." alt="Animasi teks tentang pengelolaan tugas" />

**Catat tugas, pantau tenggat, dan ikuti progres pengerjaan.**

![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![OOP](https://img.shields.io/badge/Paradigm-OOP-7C3AED?style=for-the-badge)

</div>

---

Proyek ini memiliki aplikasi manajemen tugas berbasis web dengan Flask dan versi terminal berbasis Python. Aplikasi web berada di direktori utama; versi terminal berada di `kode-projek-terminal/`.

## ✨ Fitur aplikasi web

| | Fitur | Yang bisa dilakukan |
|---|---|---|
| ➕ | Tambah tugas | Isi judul, deskripsi, deadline opsional, dan prioritas rendah, sedang, atau tinggi. |
| 📊 | Ringkasan | Lihat jumlah tugas menurut status dan jumlah tugas terlambat. |
| 📋 | Daftar tugas | Lihat tugas menurut urutan deadline; tugas tanpa deadline tampil terakhir. |
| 🔎 | Cari dan filter | Cari judul atau deskripsi, lalu gabungkan dengan filter status, prioritas rendah atau tinggi, atau tugas terlambat. |
| ✏️ | Edit tugas | Ubah judul, deskripsi, deadline, prioritas, dan status. |
| 🗑️ | Hapus tugas | Hapus tugas setelah konfirmasi di browser. |
| ⏰ | Pantau deadline | Lihat penanda deadline hari ini, besok, atau yang sudah lewat. |

Status tugas adalah `belum dikerjakan`, `sedang dikerjakan`, atau `selesai`. Tugas dianggap terlambat jika deadline sudah lewat dan statusnya belum `selesai`.

## 🚀 Menjalankan aplikasi web

Pastikan Python dan `pip` tersedia. Dari direktori utama proyek, buat lingkungan virtual:

```bash
python -m venv .venv
```

Aktifkan lingkungan virtual di Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Di macOS atau Linux:

```bash
source .venv/bin/activate
```

Pasang dependensi dan jalankan aplikasi:

```bash
python -m pip install -r requirements.txt
python app.py
```

Buka `http://127.0.0.1:5000/` di browser. Di Windows, `py` dapat digunakan sebagai pengganti `python` jika diperlukan.

Aplikasi web menggunakan Flask, Flask-SQLAlchemy, dan SQLite. Tabel dibuat saat `app.py` dijalankan. Konfigurasi saat ini menyimpan data di `instance/tugas.db`, sehingga tugas tetap ada setelah aplikasi dihentikan. Direktori `instance/` diabaikan oleh Git.

`app.py` menetapkan `SECRET_KEY` dan alamat database secara langsung serta menjalankan server Flask dalam mode debug. Konfigurasi ini ditujukan untuk pengembangan lokal.

## 💻 Menjalankan versi terminal

Versi terminal tidak memerlukan paket di `requirements.txt`. Jalankan dari direktori utama proyek:

```bash
python kode-projek-terminal/main.py
```

Program meminta nama pengguna, lalu menyediakan menu untuk menambah, melihat, mengubah, menghapus, mencari, dan memfilter tugas; mengubah status; menandai tugas selesai; serta memeriksa tugas terlambat. Tenggat wajib diisi dengan format `YYYY-MM-DD`. Data versi terminal hanya tersimpan selama program berjalan dan tidak terhubung ke database aplikasi web.

## 📁 Struktur proyek

```text
app.py                           Rute dan logika aplikasi web
database.py                      Inisialisasi Flask-SQLAlchemy
model.py                         Model database Tugas
templates/index.html             Dashboard dan formulir tambah tugas
templates/edit.html              Formulir edit tugas
static/css/style.css             Tampilan aplikasi web
static/js/script.js              Konfirmasi penghapusan tugas
kode-projek-terminal/main.py     Menu dan interaksi versi terminal
kode-projek-terminal/pengguna.py  Logika tugas versi terminal
requirements.txt                 Dependensi aplikasi web
requirements-dev.txt             Dependensi pengembangan, termasuk pytest
configure.py                     Skrip terpisah untuk membuat .env
```

`configure.py` menghasilkan `.env`, tetapi `app.py` saat ini tidak membaca pengaturan dari berkas itu. `forms.py` tersedia, tetapi masih kosong dan belum digunakan oleh aplikasi.

---

<div align="center">

**Made with 🐍 Python**

*Plan your tasks. Set your priorities. Get things done.*

</div>
