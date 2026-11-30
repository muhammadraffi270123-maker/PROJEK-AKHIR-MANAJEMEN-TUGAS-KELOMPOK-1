
const tombolHapus = document.querySelectorAll(".delete-button");

tombolHapus.forEach(function(tombol) {
    tombol.addEventListener("click", function(event) {
        const konfirmasi = confirm("Apakah kamu yakin ingin menghapus tugas ini?");

        if (konfirmasi == false) {
            event.preventDefault();
        }
    });
});
