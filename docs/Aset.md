# Daftar aset

Ada 45 aset. Sebagian besar bisa dikerjakan Claude, tetapi karakter perlu dirapikan dan suara tokoh tetap direkam manusia.

Arti kolom **Pengerja**:

- **Claude:** cukup diberi prompt, lalu dicek.
- **Claude + kamu:** Claude membuat versi awal, lalu kamu merapikan atau menjalankan alatnya.
- **Tim:** harus dikerjakan atau disetujui manusia.

## 1. Bahan awal

Lima bahan ini disiapkan lebih dulu, karena semua aset lain bergantung padanya.

| ID  | Aset                                            | Format   | Pengerja      |
|-----|-------------------------------------------------|----------|---------------|
| B01 | Naskah 5 adegan, 3 akhir, dan penutup           | Markdown | Claude + kamu |
| B02 | Daftar tanda dan saran yang disetujui ahli      | Tabel    | Tim           |
| B03 | Kontak bantuan resmi dan guru BK sekolah        | Teks     | Tim           |
| B04 | Merek HP, versi Android, giroskop, dan *viewer* | Tabel    | Tim           |
| B05 | 2–3 gambar acuan gaya visual                    | PNG      | Tim           |

## 2. Tokoh

Bagian ini paling berisiko. Prototipe pertama memakai model dasar MakeHuman (CC0) dan sudah punya ekspresi, tetapi gerak badannya masih terbatas dan belum diuji di HP. Hanya satu tokoh yang dibuat 3D, yaitu teman. Wajahnya bergerak dengan blend shape, supaya ekspresinya halus.

| ID  | Aset                                                               | Format                                        | Pengerja      |
|-----|--------------------------------------------------------------------|-----------------------------------------------|---------------|
| K01 | Model teman berseragam SMP, gaya *semi-realistis*                  | FBX, batas segitiga ditentukan setelah uji HP | Claude + kamu |
| K02 | *Rig* atau tulang tokoh                                            | FBX *humanoid*                                | Claude + kamu |
| K03 | 6 animasi: duduk diam, bicara, melihat HP, cemas, lega, mengangguk | FBX                                           | Claude + kamu |
| K04 | 5 ekspresi, kedip, dan gerak mulut                                 | Blend shape di FBX                            | Claude        |

## 3. Ruangan

Semua adegan memakai satu ruang kelas sepulang sekolah.

| ID  | Aset                                         | Format          | Pengerja |
|-----|----------------------------------------------|-----------------|----------|
| R01 | Ruang kelas: lantai, dinding, jendela, pintu | FBX             | Claude   |
| R02 | Meja dan kursi                               | FBX             | Claude   |
| R03 | HP yang dipegang teman                       | FBX             | Claude   |
| R04 | Tas, buku, dan botol minum                   | FBX             | Claude   |
| R05 | Papan tulis, jam dinding, dan poster         | FBX dan PNG     | Claude   |
| R06 | Pemandangan di luar jendela                  | PNG 1024 × 1024 | Claude   |

## 4. Tampilan

| ID  | Aset                                                        | Format          | Pengerja |
|-----|-------------------------------------------------------------|-----------------|----------|
| U01 | Tampilan obrolan buatan sendiri, tidak meniru aplikasi asli | SVG dan PNG     | Claude   |
| U02 | Foto profil kenalan berupa siluet netral                    | PNG             | Claude   |
| U03 | Ikon hadiah berupa item gim                                 | PNG             | Claude   |
| U04 | Kartu pilihan tanda                                         | PNG             | Claude   |
| U05 | Kartu pilihan saran                                         | PNG             | Claude   |
| U06 | Titik tatap dengan lingkaran 2 detik                        | PNG             | Claude   |
| U07 | Panel penjelasan                                            | PNG             | Claude   |
| U08 | Tombol berhenti                                             | PNG             | Claude   |
| U09 | Layar latihan                                               | PNG             | Claude   |
| U10 | Layar penutup dengan riwayat pilihan                        | PNG             | Claude   |
| U11 | Kartu bantuan untuk aplikasi dan dicetak                    | PNG dan PDF     | Claude   |
| U12 | Layar fasilitator                                           | PNG             | Claude   |
| U13 | 12 ikon kecil dengan gaya yang sama                         | SVG             | Claude   |
| U14 | Ikon aplikasi                                               | PNG 1024 × 1024 | Claude   |

## 5. Suara

| ID  | Aset                                       | Format             | Pengerja |
|-----|--------------------------------------------|--------------------|----------|
| S01 | Suara teman                                | WAV mono, lalu OGG | Tim      |
| S02 | Suara pemandu                              | WAV mono, lalu OGG | Tim      |
| S03 | Suasana kelas yang pelan                   | OGG, bisa diulang  | Claude   |
| S04 | 4 bunyi: notifikasi, tatap, pilih, selesai | OGG                | Claude   |

## 6. Kode

| ID  | Aset                                     | Format      | Pengerja      |
|-----|------------------------------------------|-------------|---------------|
| C01 | `StoryRunner` dan berkas cerita          | C# dan JSON | Claude        |
| C02 | `InputProvider`                          | C#          | Claude        |
| C03 | `SceneView`                              | C#          | Claude        |
| C04 | `SessionSetup`                           | C#          | Claude        |
| C05 | `SessionLogger` dan ekspor CSV           | C#          | Claude        |
| C06 | `Summary`                                | C#          | Claude        |
| C07 | Skrip penyusun ruangan otomatis di Unity | C#          | Claude        |
| C08 | Tes 8 jalur cerita                       | C#          | Claude        |
| C09 | Skrip pembuat APK                        | C#          | Claude + kamu |

## 7. Dokumen

| ID  | Aset                                           | Format  | Pengerja      |
|-----|------------------------------------------------|---------|---------------|
| D01 | Panduan fasilitator 1 halaman                  | PDF     | Claude        |
| D02 | Catatan lisensi aset dan pemakaian AI          | Tabel   | Claude + kamu |
| D03 | Lembar validasi ahli materi, media, dan bahasa | Dokumen | Claude + kamu |

## Yang tetap harus dilakukan manusia

- Menguji aplikasi di HP dan *viewer*. Claude tidak bisa merasakan pusing, melihat fokus lensa, atau menilai kenyamanan.
- Menyetujui naskah bersama ahli dan guru BK.
- Merekam suara tokoh.
- Merapikan tokoh di Blender jika bentuknya kurang pas.
- Menanyakan ke PKM Center cara menuliskan pemakaian AI di proposal dan laporan.

## Cadangan jika tokoh buatan Claude kurang bagus

1.  Pakai tokoh jadi berlisensi bebas, lalu ganti warna seragam dan wajahnya.
2.  Untuk *rig* dan animasi, pakai [Mixamo](https://helpx.adobe.com/au/creative-cloud/faq/mixamo-faq.html). Layanan ini gratis dengan akun Adobe, tetapi pernah beberapa kali bermasalah, jadi unduh hasilnya lebih awal.
