# GROOM-EDUVR: PRD

26 Des 2026 · @Jaelany

## Keputusan utama

GROOM-EDUVR adalah simulasi VR di HP Android tentang *grooming* online. Siswa SMP berperan sebagai teman korban, lalu membantu temannya mengambil keputusan.

| Hal           | Keputusan                                 | Alasan                                              |
|---------------|-------------------------------------------|-----------------------------------------------------|
| Sudut pandang | Teman korban                              | Siswa tidak mengalami langsung perlakuan *grooming* |
| Alur          | 3 adegan bercabang, 3 akhir, 1 penutup    | Siswa bisa melihat akibat dari pilihannya           |
| Perangkat     | HP Android dan *viewer*                   | Lebih murah daripada *headset* khusus               |
| Mesin         | Unity 6 dan Google Cardboard XR Plugin    | Jalur VR di HP yang masih didokumentasikan Google   |
| Pembanding    | Versi layar datar dari aplikasi yang sama | Isinya sama, yang berbeda hanya medianya            |

### Yang belum diputuskan

- Berapa HP Android bergiroskop yang bisa dipakai tim dan sekolah?
- Siapa yang menulis naskah, dan siapa ahli yang memvalidasinya?
- *Pretest-posttest* mengukur cara membantu teman, cara menjaga diri sendiri, atau keduanya?

## Tujuan dan pengguna

Setelah memakai simulasi, siswa diharapkan lebih mampu melakukan dua hal:

1.  **Mengenali tanda** *grooming* dalam percakapan online (Y1).
2.  **Memilih tindakan yang aman** untuk membantu teman, dan tahu langkah yang sama untuk dirinya sendiri (Y2).

| Pengguna                   | Kebutuhan                                                                         |
|----------------------------|-----------------------------------------------------------------------------------|
| Siswa SMP usia 13–15 tahun | Bisa dipakai tanpa pengalaman VR, tidak menakutkan, dan bisa berhenti kapan saja  |
| Fasilitator (tim)          | Bisa memulai sesi, memilih versi VR atau layar, dan mengambil data tanpa internet |
| Guru BK                    | Tahu isi simulasi dan siap mendampingi siswa                                      |
| Peneliti                   | Mendapat catatan pilihan siswa yang rapi dan tanpa nama                           |

## Ruang lingkup versi pertama

| Dibuat                                 | Tidak dibuat                              |
|----------------------------------------|-------------------------------------------|
| Latihan singkat memakai VR             | Versi iPhone dan *headset* Quest          |
| 3 adegan dengan versi A dan B          | Berjalan bebas di dunia VR                |
| 3 akhir cerita dan 1 penutup           | Percakapan dengan AI                      |
| Suara tokoh dan teks bahasa Indonesia  | Akun, login, atau server                  |
| Versi layar datar dengan isi yang sama | Rekaman suara atau kamera siswa           |
| Ekspor data ke CSV                     | Soal *pretest-posttest* di dalam aplikasi |

## Kebutuhan dan kriteria selesai

Angka target di tabel ini adalah patokan awal tim dan akan disesuaikan setelah uji coba.

| ID  | Kebutuhan                                                    | Dianggap selesai jika                              |
|-----|--------------------------------------------------------------|----------------------------------------------------|
| K1  | Siswa berlatih memilih sebelum cerita dimulai                | Siswa bisa memilih satu jawaban tanpa dibantu      |
| K2  | Setiap adegan meminta siswa mencari tanda bahaya             | Tanda utama di versi A dan B sama                  |
| K3  | Setiap adegan meminta siswa memilih saran                    | Pilihan pertama tersimpan, walaupun adegan diulang |
| K4  | Cerita berubah sesuai saran                                  | Semua 8 jalur sampai ke penutup                    |
| K5  | Penutup menampilkan riwayat pilihan dan cara mencari bantuan | Tampil di ketiga akhir cerita                      |
| K6  | Versi layar memakai isi yang sama                            | Kedua versi membaca berkas cerita yang sama        |
| K7  | Siswa bisa berhenti kapan saja                               | Tombol berhenti ada di semua adegan                |
| K8  | Aplikasi berjalan tanpa internet                             | Sesi penuh selesai dalam mode pesawat              |
| K9  | Tampilan lancar                                              | Rata-rata minimal 55 fps di HP acuan               |
| K10 | Durasi singkat                                               | Target 6–8 menit, diukur saat uji coba             |

## Risiko dan pengamanan

Risiko terbesar bukan di kode, tetapi di isi cerita dan ketersediaan HP.

| Risiko                                                     | Pengamanan                                                                           |
|------------------------------------------------------------|--------------------------------------------------------------------------------------|
| Siswa teringat pengalaman pribadi                          | Pemberitahuan di awal, tombol berhenti, guru BK di lokasi, dan kartu bantuan         |
| Isi cerita justru mengajarkan cara pelaku                  | Naskah hanya memuat tanda dan cara menolong, tanpa adegan seksual atau ancaman rinci |
| Akhir 3 terasa menyalahkan korban                          | Tokoh disebut “belum cerita”, lalu siswa diberi langkah yang masih bisa dilakukan    |
| Siswa yang selalu memilih aman melihat lebih sedikit tanda | Tanda utama disamakan di versi A dan B                                               |
| HP siswa tidak punya giroskop                              | Cek semua HP sebelum hari penelitian                                                 |
| Siswa pusing                                               | Duduk, kamera diam, dan tidak ada gerakan otomatis                                   |
| Data siswa bocor                                           | Hanya kode anonim, tanpa nama, dan data tetap di HP sampai diekspor                  |
