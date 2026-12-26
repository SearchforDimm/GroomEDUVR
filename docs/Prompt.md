# Prompt untuk Claude

Kirim satu prompt per sesi, lalu cek hasilnya di HP sebelum lanjut. Jangan meminta seluruh aplikasi dalam satu prompt.

## Persiapan

1.  Pasang Unity 6, Blender, Git, dan Claude Code di laptop.
2.  Hubungkan Claude Code ke Unity dengan [MCP for Unity](https://github.com/CoplayDev/unity-mcp), yang gratis dan berlisensi MIT. [MCP resmi Unity](https://unity.com/blog/unity-ai-mcp-how-to-get-started) juga ada, tetapi butuh masa coba atau langganan Unity AI.
3.  Buat folder `docs/` di proyek, lalu unduh tab PRD, Spec, dan Aset sebagai Markdown ke sana.
4.  Simpan P0 sebagai berkas `CLAUDE.md` di folder utama proyek.
5.  Simpan perubahan ke Git setiap kali satu prompt selesai dan lolos cek.

## P0. Aturan proyek

``` text
Proyek: GROOM-EDUVR, simulasi edukasi anti-grooming online untuk siswa SMP (13-15 tahun).
Mesin: Unity 6 (6000.0.23f1 ke atas), C#, Google Cardboard XR Plugin, Android 8.0+.
Baca docs/PRD.md, docs/Spec.md, dan docs/Aset.md sebelum mengubah apa pun.

Aturan isi:
- Siswa berperan sebagai TEMAN korban, tidak pernah sebagai korban atau pelaku.
- Tidak ada adegan seksual, ancaman rinci, atau contoh pesan yang bisa ditiru pelaku.
- Tokoh teman tidak pernah disalahkan. Setiap akhir cerita memberi jalan mencari bantuan.
- Jangan mengarang nomor layanan bantuan. Pakai isi docs/bantuan.md.
- Teks bahasa Indonesia, pendek, dan mudah dipahami siswa SMP.

Aturan teknis:
- Isi cerita hanya di JSON, tidak ditulis di dalam kode.
- Mode VR dan layar memakai cerita dan StoryRunner yang sama.
- Aplikasi harus berjalan tanpa internet. Jangan menyimpan nama, foto, atau suara siswa.
- Kamera diam. Tombol berhenti selalu bisa dijangkau.
- Batas awal: 100.000 segitiga, 60 draw call, tekstur 1024, APK 150 MB.

Cara kerja:
- Kerjakan hanya tugas yang diminta. Tulis rencana singkat dulu.
- Setelah selesai, jalankan tes, lalu sebutkan yang belum bisa kamu cek sendiri.
- Catat semua aset dan lisensinya di docs/lisensi.md.
```

## P1. Uji perangkat

``` text
Kerjakan Fase 0. Siapkan proyek Unity 6 untuk Android dengan Google Cardboard XR Plugin sesuai panduan resmi Google.
Buat satu ruangan kotak dengan 3 tombol. Tombol bisa dipilih lewat tatapan 2 detik, tombol viewer, atau sentuhan.
Tambahkan tombol untuk pindah mode VR dan layar, serta angka fps di pojok.
Buat skrip untuk menghasilkan APK. Terakhir, beri daftar yang harus aku cek di HP.
```

## P2. Sistem cerita

``` text
Kerjakan Fase 1 sesuai docs/Spec.md. Buat StoryRunner, InputProvider, SessionSetup, SessionLogger, dan Summary.
Isi 5 adegan, 3 akhir, dan penutup dengan teks sementara di JSON. Pakai kotak sebagai pengganti tokoh.
Buat tes otomatis yang menjalankan 8 jalur dan memastikan semuanya sampai ke penutup.
Pastikan pilihan pertama tetap tersimpan walaupun siswa mengulang adegan.
```

## P3. Naskah

``` text
Tulis rancangan naskah B01 untuk 5 adegan, 3 akhir, dan penutup berdasarkan docs/Spec.md.
Tokoh teman menceritakan kejadiannya. Pesan dari kenalan cukup diringkas oleh teman, jangan ditulis kata per kata.
Tanda bahaya utama di versi A dan B harus sama. Setiap kalimat maksimal 15 kata.
Target total 6-8 menit. Tandai bagian yang perlu dicek ahli dan guru BK.
Simpan sebagai Markdown untuk ditinjau. Jangan masukkan ke JSON sebelum aku bilang naskahnya disetujui.
```

## P4. Tokoh teman

``` text
Buat skrip Python Blender untuk aset K01: siswi SMP Indonesia bergaya semi-realistis, seragam putih-biru lengkap, proporsi wajar. Pakai model dasar MakeHuman yang berlisensi CC0.
Buat ekspresi dengan blend shape: datar, senang, bingung, takut, lega, kedip, dan gerak mulut. Sederhanakan mesh sampai lancar di HP acuan.
Ekspor FBX untuk Unity. Render tampak depan, samping, dan belakang supaya bisa aku nilai.
Setelah itu buat tekstur kulit, mata, dan alis dengan gaya yang sama.
Jangan meniru tokoh terkenal atau wajah orang asli.
```

## P5. Ruangan

``` text
Buat aset R01 sampai R06 lewat skrip Python Blender: satu ruang kelas SMP Indonesia sepulang sekolah, gaya semi-realistis supaya menyatu dengan tokohnya, warna hangat.
Satukan material sebanyak mungkin. Ekspor FBX, lalu susun di Unity dengan cahaya baked.
Teman duduk di depan siswa dengan jarak sekitar 1,5 meter. Laporkan jumlah segitiga dan draw call.
```

## P6. Tampilan

``` text
Buat aset U01 sampai U14 dari satu sistem warna dan huruf. Tulis sistemnya dulu di docs/gaya.md.
Tampilan obrolan harus rancangan sendiri, jangan meniru aplikasi yang sudah ada.
Teks di VR harus terbaca dari jarak 2 meter. Jangan hanya mengandalkan warna untuk membedakan pilihan.
Label aman dan berisiko tidak boleh terlihat oleh siswa sebelum memilih.
```

## P7. Bunyi

``` text
Buat aset S03 dan S04 dengan skrip Python, tanpa mengambil rekaman orang lain.
Bunyinya pelan, singkat, dan tidak mengagetkan. Ekspor OGG, lalu pasang di Unity.
Untuk S01 dan S02, siapkan daftar kalimat rekaman beserta nama berkasnya. Suara aslinya direkam tim.
```

## P8. Penyatuan dan pemeriksaan

``` text
Masukkan naskah yang sudah disetujui, suara, tokoh, ruangan, dan tampilan ke aplikasi.
Jalankan tes 8 jalur, cek ekspor CSV, dan bandingkan isi versi VR dengan versi layar.
Periksa ulang semua aturan di CLAUDE.md dan laporkan yang belum terpenuhi.
Buat APK final, panduan fasilitator 1 halaman, dan daftar uji untuk 2 HP yang berbeda.
```
