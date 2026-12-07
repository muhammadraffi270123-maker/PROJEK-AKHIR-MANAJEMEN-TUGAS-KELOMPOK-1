from abc import ABC, abstractmethod
from datetime import date


class FilterTugas(ABC):
    @abstractmethod
    def cocok(self, tugas):
        pass


class FilterAtribut(FilterTugas):
    def __init__(self, atribut, nilai):
        self.atribut = atribut
        self.nilai = nilai

    def cocok(self, tugas):
        return getattr(tugas, self.atribut) == self.nilai


class FilterTerlambat(FilterTugas):
    def cocok(self, tugas):
        return (
            tugas.deadline is not None
            and tugas.deadline < date.today()
            and tugas.status != 'selesai'
        )


def buat_daftar_filter():
    # Filter baru dapat didaftarkan tanpa mengubah cara layanan menyaring tugas.
    return {
        'belum_dikerjakan': FilterAtribut('status', 'belum dikerjakan'),
        'sedang_dikerjakan': FilterAtribut('status', 'sedang dikerjakan'),
        'selesai': FilterAtribut('status', 'selesai'),
        'prioritas_rendah': FilterAtribut('prioritas', 'rendah'),
        'prioritas_tinggi': FilterAtribut('prioritas', 'tinggi'),
        'terlambat': FilterTerlambat(),
    }
