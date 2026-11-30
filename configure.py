from pathlib import Path
from getpass import getpass
import secrets
from werkzeug.security import generate_password_hash

target = Path(__file__).resolve().parent / ".env"

if target.exists():
    raise SystemExit(".env sudah ada. Edit manual agar tidak tertimpa.")

username = input("Username petugas [petugas]: ").strip() or "petugas"

if not username.isascii() or not username.isalnum():
    raise SystemExit("Username hanya memakai huruf dan angka ASCII.")

if len(username) > 50:
    raise SystemExit("Username maksimal 50 karakter.")

password = getpass("Password baru minimal 12 karakter: ")

if not 12 <= len(password) <= 256:
    raise SystemExit("Password harus 12 sampai 256 karakter.")

if password != getpass("Ulangi password: "):
    raise SystemExit("Konfirmasi password tidak sama.")

content = (
    "APP_ENV=development\n"
    f"SECRET_KEY={secrets.token_hex(32)}\n"
    f"ADMIN_USERNAME={username}\n"
    f"ADMIN_PASSWORD_HASH='{generate_password_hash(password)}'\n"
    "DATABASE_URL=sqlite:///minipustaka.db\n"
    "MYSQL_SSL=0\n"
    "MYSQL_SSL_CA=\n"
)

with target.open("x", encoding="utf-8") as stream:
    stream.write(content)

target.chmod(0o600)

print(".env berhasil dibuat. Password tidak disimpan sebagai teks asli.")
