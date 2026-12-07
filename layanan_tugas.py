from abc import ABC, abstractmethod
from datetime import date, datetime

from filter_tugas import FilterTerlambat, buat_daftar_filter


class PenyimpananTugas(ABC):
    """Kontrak kecil untuk operasi yang dipakai layanan tugas."""

    @abstractmethod
    def semua(self):
        pass

    @abstractmethod
    def ambil(self, id_tugas):
        """Kembalikan tugas atau None jika ID tidak ditemukan."""
        pass

    @abstractmethod
    def tambah(self, data):
        pass

    @abstractmethod
    def ubah(self, tugas, data):
        pass

    @abstractmethod
    def hapus(self, tugas):
        pass


class TugasTidakDitemukan(Exception):
    pass


class LayananTugas:
    DAFTAR_PRIORITAS = ('rendah', 'sedang', 'tinggi')
    DAFTAR_STATUS = ('belum dikerjakan', 'sedang dikerjakan', 'selesai')

    def __init__(self, penyimpanan: PenyimpananTugas):
        self.penyimpanan = penyimpanan
        self.daftar_filter = buat_daftar_filter()

    def validasi(self, judul, deskripsi, deadline, prioritas, status):
        judul = judul.strip()
        if not judul:
            raise ValueError('Judul tugas harus diisi.')
        if len(judul) > 100:
            raise ValueError('Judul tugas maksimal 100 karakter.')
        if prioritas not in self.DAFTAR_PRIORITAS:
            raise ValueError('Prioritas harus rendah, sedang, atau tinggi.')
        if status not in self.DAFTAR_STATUS:
            raise ValueError('Status tugas tidak valid.')

        tanggal_deadline = None
        if deadline:
            try:
                tanggal_deadline = datetime.strptime(deadline, '%Y-%m-%d').date()
            except ValueError:
                raise ValueError('Format deadline tidak valid.') from None

        return {
            'judul': judul,
            'deskripsi': deskripsi.strip(),
            'deadline': tanggal_deadline,
            'prioritas': prioritas,
            'status': status,
        }

    def tambah(self, judul, deskripsi='', deadline='', prioritas='sedang',
               status='belum dikerjakan'):
        data = self.validasi(judul, deskripsi, deadline, prioritas, status)
        return self.penyimpanan.tambah(data)

    def ambil(self, id_tugas):
        tugas = self.penyimpanan.ambil(id_tugas)
        if tugas is None:
            raise TugasTidakDitemukan('Tugas tidak ditemukan.')
        return tugas

    def ubah(self, id_tugas, judul, deskripsi='', deadline='',
             prioritas='sedang', status='belum dikerjakan'):
        tugas = self.ambil(id_tugas)
        # Semua input diperiksa sebelum data lama diubah.
        data = self.validasi(judul, deskripsi, deadline, prioritas, status)
        return self.penyimpanan.ubah(tugas, data)

    def tandai_selesai(self, id_tugas):
        tugas = self.ambil(id_tugas)
        if tugas.status != 'selesai':
            data = {
                'judul': tugas.judul,
                'deskripsi': tugas.deskripsi,
                'deadline': tugas.deadline,
                'prioritas': tugas.prioritas,
                'status': 'selesai',
            }
            self.penyimpanan.ubah(tugas, data)
        return tugas

    def hapus(self, id_tugas):
        self.penyimpanan.hapus(self.ambil(id_tugas))

    def daftar(self, cari='', filter_tugas=''):
        hasil = self.penyimpanan.semua()
        kata_kunci = cari.strip().lower()
        if kata_kunci:
            hasil = [
                tugas for tugas in hasil
                if kata_kunci in tugas.judul.lower()
                or kata_kunci in (tugas.deskripsi or '').lower()
            ]

        if filter_tugas:
            pilihan = self.daftar_filter.get(filter_tugas)
            if pilihan is None:
                raise ValueError('Filter tugas tidak valid.')
            hasil = [tugas for tugas in hasil if pilihan.cocok(tugas)]

        return sorted(hasil, key=self.urutan_deadline)

    @staticmethod
    def urutan_deadline(tugas):
        return (tugas.deadline is None, tugas.deadline or date.max, tugas.id)

    def ringkasan(self):
        semua = self.penyimpanan.semua()
        terlambat = FilterTerlambat()
        hasil = {
            'total_tugas': len(semua),
            'tugas_belum_selesai': 0,
            'tugas_sedang_dikerjakan': 0,
            'tugas_selesai': 0,
            'tugas_terlambat': 0,
        }
        kunci_status = {
            'belum dikerjakan': 'tugas_belum_selesai',
            'sedang dikerjakan': 'tugas_sedang_dikerjakan',
            'selesai': 'tugas_selesai',
        }
        for tugas in semua:
            kunci = kunci_status.get(tugas.status)
            if kunci:
                hasil[kunci] += 1
            if terlambat.cocok(tugas):
                hasil['tugas_terlambat'] += 1
        return hasil

    def tugas_terdekat(self):
        for tugas in self.daftar():
            if tugas.deadline is not None and tugas.status != 'selesai':
                return tugas
        return None
