# Bahan VR GROOM-EDUVR

Mulai dari `prototipe/Buka prototipe.html`. Klik dua kali, lalu tunggu kelasnya muncul. Tidak perlu internet.

## Isi folder

| Tempat           | Isi                                                                          |
| ---------------- | ---------------------------------------------------------------------------- |
| `docs/`          | PRD, Spec, Plan, Task, Aset, Prompt, dan daftar lisensi                      |
| `docs/word/`     | Versi Word dari dokumen yang sama, ditambah draf BAB 4                       |
| `prototipe/`     | Prototipe siap buka dan kode sumbernya                                       |
| `aset-3d/`       | Rara (`teman.glb`) dan ruang kelas (`kelas.glb`)                             |
| `aset-3d/skrip/` | Skrip Python yang membuat kedua model itu                                    |
| `referensi/`     | Jurnal Aulia dkk., terjemahannya, panduan PKM 2027, dan gambar alur dari tim |

## Yang perlu diingat

- Naskah di prototipe masih rancangan. Ahli dan guru BK belum memeriksanya.
- Prototipe ini versi web untuk melihat tampilan dan alur. Aplikasi akhirnya tetap dibuat di Unity.
- Gambar alur di draf BAB 4 masih versi lama yang belum bercabang. Alur yang disetujui ada di `docs/alur-cerita.png`.
- `docs/bantuan.md` disebut di aturan proyek, tetapi belum ada. Isinya kontak bantuan resmi dan guru BK dari tim.
- Rara dan kelasnya berisi sekitar 203.000 segitiga, sedangkan batas awal di Spec 100.000. Sederhanakan dulu sebelum dipakai di HP.

## Memakai model 3D di Unity

Unity tidak membuka berkas `.glb` secara bawaan. Pasang paket glTFast (`com.unity.cloud.gltfast`) lewat Package Manager, lalu salin berkasnya ke folder `Assets`. Langkah ini belum dicoba dengan kedua model tersebut.

## Mengubah prototipe

Teks cerita ada di `prototipe/kode/cerita.js`. Kode sumbernya harus dibuka lewat server lokal dan butuh internet. Jalankan perintah ini di folder utama, lalu buka `http://localhost:8000/prototipe/kode/`.

    python -m http.server 8000

Perubahan di kode sumber tidak otomatis masuk ke `Buka prototipe.html`.

## Membuat ulang model 3D

Salin repositori MakeHuman ke `aset-3d/skrip/mh` dan MPFB2 ke `aset-3d/skrip/mpfb`. Pasang `bpy`, `numpy`, `scipy`, `pillow`, dan `opencv-python`. Lalu jalankan `rakit.py` untuk Rara atau `roomglb.py` untuk kelas dari folder skrip.
