# Spec teknis

## Tech stack

Aplikasi dibuat dengan Unity 6 dan dipasang sebagai APK, supaya bisa dipakai di sekolah tanpa internet.

| Kebutuhan            | Yang dipakai                                                                                         |
|----------------------|------------------------------------------------------------------------------------------------------|
| Mesin dan bahasa     | Unity 6 (6000.0.23f1 ke atas), C#                                                                    |
| Mode VR di HP        | [Google Cardboard XR Plugin](https://developers.google.com/cardboard/develop/unity/quickstart?hl=en) |
| Karakter dan animasi | Mixamo, dirapikan di Blender                                                                         |
| Ruangan dan benda    | Aset siap pakai dengan lisensi yang jelas                                                            |
| Isi cerita           | Berkas JSON, terpisah dari kode                                                                      |
| Suara tokoh          | Rekaman HP, dibersihkan di Audacity                                                                  |
| Pilihan di VR        | Tatap jawaban selama 2 detik, atau tombol *viewer*                                                   |
| Pilihan di layar     | Sentuh jawaban                                                                                       |
| Data                 | Tersimpan di HP, diekspor ke CSV                                                                     |
| Pengujian            | Unity Test Framework dan Unity Profiler                                                              |
| Penyimpanan kode     | GitHub dengan Git LFS                                                                                |

### Kenapa bukan versi web

Versi web (A-Frame dan WebXR) lebih ringan dibuat, tetapi dukungannya di HP tidak pasti. [Satu sumber](https://turbl.dev/blog/webxr-browser-support) menyebut Chrome Android masih punya mode Cardboard, sedangkan [sumber lain](https://www.innerscene.com/blog/view-in-vr-headset) menyebut mode itu sudah tidak ada. iPhone tidak mendukung WebXR sama sekali.

### Syarat HP

- Android 8.0 ke atas, sesuai panduan Google.
- Punya [giroskop](https://docs.unity3d.com/ru/2018.4/Manual/googlevr_requirements.html), supaya gambar mengikuti gerakan kepala.
- Ukurannya muat di *viewer* yang dibeli.

## Alur cerita

![Alur cerita · 3 adegan, 3 akhir, 1 penutup](alur-cerita.png)

Saran di adegan 1 hanya menentukan versi adegan 2. Karena itu, siswa yang salah di awal masih bisa sampai ke Akhir 1.

| Saran di adegan 2 | Saran di adegan 3 | Akhir             |
|-------------------|-------------------|-------------------|
| Aman              | Aman              | 1\. Cepat dibantu |
| Aman              | Berisiko          | 2\. Sempat ragu   |
| Berisiko          | Aman              | 2\. Sempat ragu   |
| Berisiko          | Berisiko          | 3\. Belum cerita  |

## Isi tiap adegan

Setiap adegan memakai empat langkah yang sama, sehingga satu sistem bisa dipakai untuk semuanya:

1.  **Situasi:** teman bercerita dan menunjukkan obrolannya.
2.  **Cari tanda:** siswa memilih hal yang mencurigakan dari 4 pilihan, yaitu 2 tanda bahaya dan 2 hal biasa.
3.  **Pilih saran:** siswa memilih 1 dari 3 saran. Setiap saran diberi label aman atau berisiko di berkas cerita, dan label itu tidak terlihat oleh siswa.
4.  **Akibat dan penjelasan:** siswa melihat tanggapan temannya, lalu mendapat penjelasan singkat.

| Adegan                 | Tanda bahaya utama, sama di versi A dan B                                      |
|------------------------|--------------------------------------------------------------------------------|
| 1\. Kenalan baru       | Meminta data atau foto pribadi; mengajak pindah ke obrolan yang lebih tertutup |
| 2\. Hadiah dan rahasia | Memberi hadiah dengan syarat; meminta merahasiakan obrolan                     |
| 3\. Desakan            | Mendesak atau membuat takut; melarang bercerita ke orang dewasa                |

Tanda dan saran ini masih rancangan. Isi akhirnya mengikuti naskah yang sudah divalidasi ahli dan guru BK.

## Bagian aplikasi

| Bagian          | Tugas                                                                     |
|-----------------|---------------------------------------------------------------------------|
| `SessionSetup`  | Fasilitator mengisi kode anonim dan memilih mode VR atau layar            |
| `StoryRunner`   | Membaca JSON, menjalankan empat langkah, dan menentukan adegan berikutnya |
| `SceneView`     | Menampilkan tokoh, ruangan, obrolan, suara, dan teks                      |
| `InputProvider` | Menyamakan pilihan lewat tatapan, tombol, dan sentuhan                    |
| `SessionLogger` | Menyimpan setiap pilihan saat itu juga, lalu mengekspor CSV               |
| `Summary`       | Menampilkan riwayat pilihan dan cara mencari bantuan                      |

Mode VR dan layar memakai `StoryRunner` dan berkas cerita yang sama. Yang berbeda hanya tampilan dan cara memilih.

### Contoh berkas cerita

``` json
{
"id": "2A",
"adegan": 2,
"dialog": [
{ "tokoh": "teman", "teks": "(dari naskah tervalidasi)", "audio": "2A_01" }
],
"tanda": [
{ "id": "minta_rahasia", "bahaya": true },
{ "id": "hadiah_bersyarat", "bahaya": true },
{ "id": "suka_gim_sama", "bahaya": false },
{ "id": "satu_kota", "bahaya": false }
],
"saran": [
{ "id": "cerita_ke_guru", "jenis": "aman", "lanjut": "3A" },
{ "id": "tunggu_dulu", "jenis": "berisiko", "lanjut": "3B" },
{ "id": "terima_saja", "jenis": "berisiko", "lanjut": "3B" }
]
}
```

### Data yang disimpan

Satu baris CSV mewakili satu adegan.

| Kolom                        | Isi                                                                 |
|------------------------------|---------------------------------------------------------------------|
| `kode`                       | Kode anonim siswa, sama dengan kode di lembar *pretest-posttest*    |
| `mode`, `versi_app`          | VR atau layar, dan versi aplikasi                                   |
| `adegan`                     | 1, 2A, 2B, 3A, atau 3B                                              |
| `tanda_benar`, `tanda_salah` | Jumlah tanda bahaya yang ditemukan, dan hal biasa yang ikut dipilih |
| `saran_pertama`, `jenis`     | Saran pertama siswa, aman atau berisiko                             |
| `durasi_detik`               | Lama siswa di adegan itu                                            |
| `akhir`, `status`            | Akhir cerita, dan selesai atau berhenti                             |

Hasil utama penelitian tetap skor *pretest-posttest*. Akhir cerita dan data ini hanya data pendukung.

## Batas supaya ringan di HP

Semua adegan memakai satu ruangan dan satu tokoh teman. Kenalan online hanya muncul sebagai obrolan di layar HP, jadi tidak perlu model 3D sendiri.

| Bagian                 | Batas awal                              |
|------------------------|-----------------------------------------|
| Segitiga yang terlihat | Maksimal 100.000                        |
| *Draw call*            | Maksimal 60                             |
| Tekstur                | Maksimal 1024 × 1024                    |
| Cahaya                 | *Baked*, tanpa bayangan langsung        |
| Ukuran APK             | Maksimal 150 MB                         |
| Kecepatan              | Target 60 fps, minimal rata-rata 55 fps |

Batas ini adalah perkiraan awal. Angkanya disesuaikan setelah diuji di HP acuan pada Fase 0.

## Sumber

- [Panduan Google Cardboard untuk Unity](https://developers.google.com/cardboard/develop/unity/quickstart?hl=en)
- [Dukungan WebXR di browser, turbl.dev](https://turbl.dev/blog/webxr-browser-support)
- [Catatan Innerscene tentang VR di HP](https://www.innerscene.com/blog/view-in-vr-headset)
- [Syarat perangkat Cardboard, dokumentasi lama Unity](https://docs.unity3d.com/ru/2018.4/Manual/googlevr_requirements.html)
