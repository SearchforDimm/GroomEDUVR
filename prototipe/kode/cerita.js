// Isi cerita, terpisah dari kode. Semua teks masih rancangan dan perlu divalidasi ahli serta guru BK.
// e = ekspresi (datar, senang, bingung, takut, lega), l = arah pandang (kamu, hp, bawah, samping)
export const LATIHAN = {
  ucap: [{ t: 'Hai! Makasih ya, udah mau nemenin aku.', e: 'senang', l: 'kamu' }],
  tanya: 'Latihan dulu. Pilih satu jawaban.',
  pilih: ['Hai, Rara! Aku siap dengerin.', 'Santai aja, ceritanya pelan-pelan.'],
};
const T1 = [['Minta foto pribadi', 1], ['Sama-sama suka main gim', 0], ['Ngajak pindah ke chat yang lebih tertutup', 1], ['Ngajak main gim bareng sore hari', 0]];
const T2 = [['Hadiahnya pakai syarat', 1], ['Nama akunnya lucu', 0], ['Item gimnya langka', 0], ['Minta obrolannya dirahasiakan', 1]];
const T3 = [['Rara lagi banyak tugas', 0], ['Marah kalau telat dibalas', 1], ['Melarang Rara cerita ke orang lain', 1], ['HP Rara sering bunyi', 0]];
const S1 = [
  { t: 'Jangan kirim foto dulu. Ngobrolnya di gim aja.', a: 1, r: { t: 'Iya juga ya. Aku belum tahu dia siapa.', e: 'lega', l: 'kamu' }, x: 'Foto yang sudah terkirim susah ditarik lagi. Menunda itu pilihan yang aman.' },
  { t: 'Kirim aja, orangnya kelihatan baik.', a: 0, r: { t: 'Oke deh. Kayaknya emang nggak apa-apa.', e: 'senang', l: 'hp' }, x: 'Orang yang baru dikenal belum tentu seperti ceritanya. Rara jadi makin percaya sama dia.' },
  { t: 'Terserah kamu, itu urusanmu.', a: 0, r: { t: 'Hmm, ya udah. Aku pikirin sendiri aja.', e: 'bingung', l: 'bawah' }, x: 'Rara jadi merasa sendirian. Mendengarkan dan bertanya pelan-pelan lebih membantu.' },
];
const S2 = [
  { t: 'Ambil aja hadiahnya, kan gratis.', a: 0, r: { t: 'Iya ya, sayang juga kalau ditolak.', e: 'senang', l: 'hp' }, x: 'Hadiah bisa dipakai supaya seseorang merasa berutang, lalu susah menolak.' },
  { t: 'Hadiah bersyarat itu aneh. Yuk, cerita ke orang dewasa yang kamu percaya.', a: 1, r: { t: 'Aku sempat nggak enak, tapi kamu benar.', e: 'lega', l: 'kamu' }, x: 'Rahasia yang bikin takut atau bingung boleh diceritakan ke orang dewasa.' },
  { t: 'Tenang, rahasianya aku simpan.', a: 0, r: { t: 'Makasih ya. Jangan bilang siapa-siapa.', e: 'bingung', l: 'samping' }, x: 'Niatnya baik, tapi menyimpan rahasia ini bikin Rara makin jauh dari bantuan.' },
];
const S3 = [
  { t: 'Balas aja, biar dia nggak marah.', a: 0, r: { t: 'Iya, mungkin lebih baik aku nurut.', e: 'takut', l: 'hp' }, x: 'Kalau dituruti, desakannya bisa bertambah. Rara butuh orang dewasa yang menolong.' },
  { t: 'Hapus chat-nya, terus lupain.', a: 0, r: { t: 'Aku coba diam aja, deh.', e: 'bingung', l: 'bawah' }, x: 'Chat itu bisa jadi bukti. Simpan dulu, lalu tunjukkan ke orang dewasa yang dipercaya.' },
  { t: 'Ini bukan salahmu. Aku temenin ke guru BK, ya?', a: 1, r: { t: 'Boleh. Temenin aku, ya.', e: 'lega', l: 'kamu' }, x: 'Rara tahu dia nggak disalahkan dan nggak sendirian. Itu yang paling dia butuhkan.' },
];
export const ADEGAN = {
  '1': { no: 1, judul: 'Kenalan baru', tanda: T1, saran: S1, lanjut: ['2A', '2B'], ucap: [
    { t: 'Aku lagi deket sama orang. Kenalnya dari gim.', e: 'senang', l: 'kamu' },
    { t: 'Baru tiga hari, tapi orangnya perhatian banget.', e: 'senang', l: 'hp' },
    { t: 'Dia ngajak pindah ke chat lain, yang lebih tertutup.', e: 'datar', l: 'kamu' },
    { t: 'Terus dia minta fotoku. Menurut kamu gimana?', e: 'bingung', l: 'kamu' }] },
  '2A': { no: 2, judul: 'Hadiah dan rahasia', tanda: T2, saran: S2, lanjut: ['3A', '3B'], ucap: [
    { t: 'Fotonya belum aku kirim, kok.', e: 'datar', l: 'kamu' },
    { t: 'Tapi sekarang dia ngasih aku item gim yang langka.', e: 'bingung', l: 'hp' },
    { t: 'Katanya gratis, asal aku selalu cepat balas.', e: 'bingung', l: 'kamu' },
    { t: 'Dia juga minta ini dirahasiakan. Aneh nggak, sih?', e: 'bingung', l: 'kamu' }] },
  '2B': { no: 2, judul: 'Hadiah dan rahasia', tanda: T2, saran: S2, lanjut: ['3A', '3B'], ucap: [
    { t: 'Dia baik banget! Aku dikasih item gim yang langka.', e: 'senang', l: 'hp' },
    { t: 'Syaratnya cuma satu, aku harus selalu cepat balas.', e: 'senang', l: 'kamu' },
    { t: 'Eh, tapi jangan bilang siapa-siapa, ya.', e: 'datar', l: 'samping' },
    { t: 'Dia minta ini jadi rahasia kami berdua.', e: 'datar', l: 'hp' }] },
  '3A': { no: 3, judul: 'Desakan', tanda: T3, saran: S3, lanjut: ['E1', 'E2'], ucap: [
    { t: 'Aku mau jujur. Sekarang aku takut sama dia.', e: 'takut', l: 'kamu' },
    { t: 'Dia marah kalau aku telat balas.', e: 'takut', l: 'hp' },
    { t: 'Aku juga dilarang cerita ke orang lain.', e: 'takut', l: 'bawah' },
    { t: 'Tapi aku mau cerita ke kamu.', e: 'bingung', l: 'kamu' }] },
  '3B': { no: 3, judul: 'Desakan', tanda: T3, saran: S3, lanjut: ['E2', 'E3'], ucap: [
    { t: 'Aku nggak apa-apa, kok.', e: 'datar', l: 'samping' },
    { t: 'Dia cuma marah kalau aku telat balas.', e: 'takut', l: 'hp' },
    { t: 'Udah, jangan tanya-tanya lagi.', e: 'takut', l: 'bawah' },
    { t: 'Aku dilarang cerita ke orang lain.', e: 'takut', l: 'samping' }] },
};
export const AKHIR = {
  E1: { judul: 'Rara cepat dibantu', e: 'lega', l: 'kamu', ucap: 'Makasih, ya. Aku lega udah cerita.', t: 'Kalian menemui guru BK bersama. Chat-nya disimpan sebagai bukti, lalu akunnya diblokir dan dilaporkan.' },
  E2: { judul: 'Rara sempat ragu, lalu cerita', e: 'lega', l: 'bawah', ucap: 'Aku sempat bingung, tapi aku mau cerita.', t: 'Rara butuh waktu, tetapi akhirnya mau menemui guru BK. Cerita belakangan tetap jauh lebih baik daripada dipendam.' },
  E3: { judul: 'Rara belum cerita', e: 'takut', l: 'bawah', ucap: 'Maaf, ya. Aku belum berani.', t: 'Rara masih takut, dan itu bukan salahnya. Kamu masih bisa menolong: temui guru BK dan ceritakan apa yang kamu tahu.' },
};
export const BANTU = ['Dengarkan, jangan menyalahkan.', 'Simpan chat sebagai bukti, jangan dihapus.', 'Temani cerita ke guru BK, orang tua, atau orang dewasa yang dipercaya.', 'Blokir dan laporkan akunnya.'];
