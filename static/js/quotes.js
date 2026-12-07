(function () {
    "use strict";

    const DAFTAR_KUTIPAN = [
        {
            teks: "Kita hanya dapat melihat jarak pendek ke depan, tetapi di sana sudah banyak hal yang perlu dikerjakan.",
            tokoh: "Alan Turing",
            bidang: "Ilmu Komputer"
        },
        {
            teks: "Tidak ada yang perlu ditakuti dalam hidup, hanya perlu dipahami. Sekarang saatnya memahami lebih banyak, agar kita lebih sedikit merasa takut.",
            tokoh: "Marie Curie",
            bidang: "Fisika & Kimia"
        },
        {
            teks: "Kesederhanaan adalah prasyarat bagi keandalan.",
            tokoh: "Edsger W. Dijkstra",
            bidang: "Ilmu Komputer"
        },
        {
            teks: "Kesempatan selalu berpihak pada pikiran yang siap.",
            tokoh: "Louis Pasteur",
            bidang: "Mikrobiologi"
        },
        {
            teks: "Jika saya dapat melihat lebih jauh, itu karena saya berdiri di atas bahu para raksasa.",
            tokoh: "Isaac Newton",
            bidang: "Fisika & Matematika"
        },
        {
            teks: "Seseorang yang berani menyia-nyiakan satu jam waktunya belum menemukan nilai kehidupan.",
            tokoh: "Charles Darwin",
            bidang: "Biologi"
        },
        {
            teks: "Ilmu pengetahuan adalah hal yang cukup kita pahami untuk dijelaskan kepada komputer. Seni adalah segala hal lainnya yang kita lakukan.",
            tokoh: "Donald Knuth",
            bidang: "Ilmu Komputer"
        },
        {
            teks: "Di suatu tempat, sesuatu yang luar biasa sedang menunggu untuk diketahui.",
            tokoh: "Carl Sagan",
            bidang: "Astronomi"
        },
        {
            teks: "Kalimat paling berbahaya dalam bahasa adalah, 'Kita selalu melakukannya dengan cara ini.'",
            tokoh: "Grace Hopper",
            bidang: "Ilmu Komputer"
        },
        {
            teks: "Sukai apa yang kamu kerjakan, maka kamu akan memberikan hasil terbaik.",
            tokoh: "Katherine Johnson",
            bidang: "Matematika"
        }
    ];

    const elemenKutipan = document.getElementById("scientist-quote");
    const elemenTokoh = document.getElementById("scientist-author");
    const tombolGanti = document.getElementById("next-quote-btn");

    if (!elemenKutipan || !elemenTokoh || DAFTAR_KUTIPAN.length === 0) {
        return;
    }

    let indeksAktif = Math.floor(Math.random() * DAFTAR_KUTIPAN.length);

    function tampilkanKutipan(indeks, denganTransisi) {
        const kutipan = DAFTAR_KUTIPAN[indeks];
        if (!kutipan) {
            return;
        }

        const terapkan = function () {
            elemenKutipan.textContent = "\u201C" + kutipan.teks + "\u201D";
            elemenTokoh.textContent = "\u2014 " + kutipan.tokoh + " \u00B7 " + kutipan.bidang;
        };

        if (!denganTransisi) {
            terapkan();
            return;
        }

        elemenKutipan.classList.add("is-fading");
        elemenTokoh.classList.add("is-fading");

        window.setTimeout(function () {
            terapkan();
            elemenKutipan.classList.remove("is-fading");
            elemenTokoh.classList.remove("is-fading");
        }, 160);
    }

    function pilihIndeksBerikutnya() {
        if (DAFTAR_KUTIPAN.length <= 1) {
            return 0;
        }
        let indeksBaru = indeksAktif;
        while (indeksBaru === indeksAktif) {
            indeksBaru = Math.floor(Math.random() * DAFTAR_KUTIPAN.length);
        }
        return indeksBaru;
    }

    tampilkanKutipan(indeksAktif, false);

    if (tombolGanti) {
        tombolGanti.addEventListener("click", function () {
            indeksAktif = pilihIndeksBerikutnya();
            tampilkanKutipan(indeksAktif, true);
        });
    }
})();
