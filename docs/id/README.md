# Muslim Calendar: panduan pengguna

🌐 [Français](../fr/README.md) · [English](../en/README.md) · **Bahasa Indonesia** · [العربية](../ar/README.md)

Muslim Calendar menghitung **jadwal salat**, **tanggal Hijriah**, **hari
besar Islam**, dan **arah kiblat** langsung di Home Assistant. Semuanya
dihitung secara lokal: tidak ada layanan internet yang dipanggil.

- [1. Instalasi](#1-instalasi)
- [2. Pengaturan](#2-pengaturan)
- [3. Kartu](#3-kartu)
- [4. Sensor](#4-sensor)
- [5. Bahasa nama Hijriah](#5-bahasa-nama-hijriah)
- [6. Otomasi: azan dan lainnya](#6-otomasi-azan-dan-lainnya)
- [7. Assist: bertanya dengan suara](#7-assist-bertanya-dengan-suara)
- [8. Pertanyaan umum](#8-pertanyaan-umum)

---

## 1. Instalasi

Muslim Calendar memerlukan **Home Assistant 2025.12** atau lebih baru.

1. Buka **HACS** → menu ⋮ → **Custom repositories** (repositori khusus).
2. Tambahkan `https://github.com/lunarok/muslim_calendar` dengan jenis **Integration**.
3. Cari **Muslim Calendar**, klik **Download**, lalu **mulai ulang Home
   Assistant**.
4. **Pengaturan → Perangkat & layanan → Tambahkan integrasi → Muslim
   Calendar**.

Kartu sudah disertakan dalam integrasi dan dimuat otomatis.

> Sebelumnya memakai **Prayer Horizon Card**? Hapus dari HACS (dan resource
> Lovelace-nya jika ditambahkan manual). Dasbor yang memakai
> `custom:prayer-horizon-card` tetap berfungsi.

## 2. Pengaturan

Hanya ada satu entri **Muslim Calendar**, dengan satu **lokasi** untuk setiap
tempat yang diikuti: rumah, orang atau ponsel yang ikut bepergian, keluarga
di kota lain... Tambahkan lewat **Tambah lokasi** di halaman integrasi.
Setiap lokasi punya perangkat sendiri dengan namanya (`sensor.rumah_fajr`)
dan pengaturan sendiri, diubah dari menunya ⋮ → **Konfigurasi ulang**.
**Konfigurasi** mengubah pengaturan bersama untuk semua lokasi: bahasa nama,
tanggal Hijriah (selisih, awal hari, bulan yang ditetapkan setelah rukyat)
dan peristiwa tambahan. Integrasi dimuat ulang untuk menerapkan perubahan.

> **Dari versi 2.4 atau sebelumnya**: setiap entri menjadi lokasi dari entri
> tunggal, dengan judul, pengaturan, perangkat, dan entitasnya. ID entitas,
> ID unik, dan atribut tidak berubah. Pengaturan bersama diambil dari entri
> pertama.

**Tambah aksi salat** (3.0), di halaman yang sama, membuat aturan yang
menjalankan aksi pada waktu salat di suatu lokasi (lampu, tirai, TV…):
lihat [§ 6](#6-otomasi-azan-dan-lainnya). Bagian **Notifikasi** di lokasi
mengirim pesan teks saat azan.

| Pengaturan lokasi | Saran |
|---|---|
| **Nama** | misalnya *Rumah*, atau nama Anda untuk ponsel; entitas diberi nama ini |
| **Lokasi** | rumah, seseorang, atau ponsel (jadwal dan kiblat mengikuti posisinya dan dihitung ulang begitu posisinya berubah), atau koordinat khusus di peta |
| **Metode perhitungan** | pakai metode masjid Anda atau lembaga resmi negara Anda (di Indonesia, Kemenag memakai Subuh 20° / Isya 18°: pilih **Khusus** dengan sudut itu) |
| **Asar** | Syafi'i, Maliki, Hanbali (bayangan = 1×) atau Hanafi (bayangan = 2×, lebih lambat) |
| **Lintang tinggi** | batas Subuh dan Isya saat malam pendek: tengah malam (bawaan, seperti versi sebelumnya), sepertujuh malam, atau sudut senja. Di lingkar kutub, waktu dari hari terdekat yang memiliki matahari terbit dan terbenam digunakan |
| **Sudut Subuh / Isya** | hanya untuk metode « Khusus » |
| **Sesuaikan waktu** | menit yang ditambah atau dikurangi pada setiap salat, agar sesuai jadwal masjid |
| **Imsak** | menit sebelum Subuh (bawaan 10; 0, 15, atau 20 tergantung masjid) |
| **Ikamah** | menit antara azan dan ikamah (10; 5 untuk Magrib dan Isya) |
| **Waktu Jumat** | waktu salat Jumat di masjid Anda; kosong: waktu Zuhur |
| **Waktu makruh** | lama waktu setelah matahari terbit, sebelum tengah hari, dan sebelum terbenam |

| Pengaturan bersama (Konfigurasi) | Saran |
|---|---|
| **Bahasa nama bulan dan peristiwa** | lihat [§ 5](#5-bahasa-nama-hijriah) |
| **Selisih tanggal Hijriah** | −2 sampai +2 hari jika negara Anda mengikuti rukyat |
| **Awal hari Hijriah** | **Magrib** (bawaan untuk entri baru): tanggal Hijriah berganti saat matahari terbenam dan malam-malam (Lailatul Qadar, Nisfu Syakban, Isra Mikraj, sepuluh malam terakhir) dimulai sejak petang sebelumnya. **Tengah malam**: perilaku sebelum 2.3, dipertahankan untuk entri yang sudah ada |
| **Hitung puasa makruh** | aktif secara bawaan: hari syak dan Jumat atau Sabtu yang dipuasakan sendiri ditandai makruh oleh sensor Puasa haram. Mazhab berbeda pendapat |
| **Peristiwa tambahan** | Tasua, Hari Tarwiyah, dan Hari Tasyrik (aktif secara bawaan); Ayyamul Bidh, Senin dan Kamis, enam hari Syawal, dan malam ganjil sepuluh terakhir (nonaktif secara bawaan karena berulang setiap minggu atau bulan) |

Metode yang tersedia (sudut di [README](../../README.md#calculation-methods)): `isna`, `moonsighting`, `mwl`, `makkah`, `egypt`, `karachi`, `kuwait`, `qatar`, `dubai`, `singapore`, `jakim`, `kemenag`, `france`, `france_15`, `france_18`, `turkey`, `algeria`, `tunisia`, `morocco`, `russia`, `tehran`, `jafari`, `london`, `custom`.

## 3. Kartu

Edit dasbor → **Tambah kartu** → **Muslim Calendar**, lalu atur semuanya di editor visual:

- **Lokasi**: sejak 2.5 setiap lokasi (Rumah, Saya…) punya perangkat sendiri; pilih yang ditampilkan kartu.
- **Waktu yang ditampilkan**: Imsak, Terbit dan Tahajud dapat ditambah atau dihapus; ikamah dapat tampil di bawah setiap salat; pada hari Jumat, salat Jumat menggantikan Zuhur.
- **Garis waktu hari ini**: 24 jam dengan waktu salat, saat ini, dan tiga waktu makruh yang diarsir (terbit, istiwa, terbenam). Sentuh garis waktu untuk melihat jam salat atau waktu makruh.
- **Judul**: lokasi, dan zona waktunya bila berbeda dari Home Assistant (`Jakarta · UTC+7` saat bepergian). Kiblat ada di baris tanggal Hijriah (`show_qibla: false` menyembunyikannya).
- **Ramadan**: selama Ramadan (atau setiap hari dengan `ramadan_mode: on`), hari Ramadan, hitung mundur berbuka atau imsak, dan malam mulia.
- **Puasa**: di luar Ramadan, satu baris saat puasa sunah hari ini atau besok, haram (Id, Tasyrik) atau makruh.
- **Tampilan bulan**: tombol di samping jam (atau `view: month`) menampilkan jadwal bulan ini dengan tanggal Hijriah, tombol bulan sebelumnya/berikutnya dan **Cetak**. Tombol **Ramadan** menampilkan jadwal dari tanggal 1 sampai akhir Ramadan. Waktu berasal dari aksi `get_times`. Pencetakan berfungsi dari peramban.
- **Ukuran**: ringkas, normal, atau besar untuk tablet dinding.

Kartu mengikuti bahasa dan tema Home Assistant dan menemukan entitas lokasi sendiri, meskipun namanya diubah.

```yaml
type: custom:muslim-calendar-card
device: <id perangkat>     # lokasi (satu perangkat per lokasi): bawaan yang pertama
view: day                  # day, month atau ramadan (jadwal yang dapat dicetak)
size: normal               # compact, normal atau large (tablet)
times: [fajr, shuruq, dhuhr, asr, maghrib, isha]  # juga: imsak, tahajjud
show_iqamah: false         # ikamah di bawah setiap salat
show_jumua: true           # Jumat menggantikan Zuhur pada hari Jumat
show_location: false       # nama lokasi di atas
show_clock: true
show_timeline: true        # garis waktu hari ini
show_makruh: true          # waktu makruh pada garis waktu
show_fasting: true         # puasa sunah atau haram, hari ini dan besok
ramadan_mode: auto         # auto (selama Ramadan), on (setiap hari) atau off
show_events: true
events_count: 2            # 1 sampai 5
show_qibla: true
```

Dasbor yang masih memakai `custom:prayer-horizon-card` tetap berfungsi, tetapi nama itu hanya untuk kompatibilitas: ganti `type: custom:prayer-horizon-card` dengan `type: custom:muslim-calendar-card` (opsi sama) untuk memakai editor visual.

## 4. Sensor

| Sensor | Status | Berguna untuk |
|---|---|---|
| Subuh, Terbit, Zuhur, Asar, Magrib, Isya | waktu hari ini | memicu azan |
| Ikamah Subuh… Isya | waktu ikamah | pengingat sebelum ikamah |
| Imsak | beberapa menit sebelum Subuh (dapat diatur, bawaan 10) | sahur di bulan Ramadan |
| Tahajud | awal sepertiga malam terakhir | bangun untuk salat malam |
| Salat berikutnya | `Fajr`… `Isha` | atribut `next_prayer_key`, `next_prayer_name`, `next_prayer_time`, `next_prayer_minutes_until`, `next_prayer_iqamah` |
| Waktu salat berikutnya | `HH:MM` | tampilan |
| Imsak besok, Salat besok | waktu besok | menyiapkan alarm |
| Tanggal Hijriah (dan besok) | `21 Jumadilakhir 1448` | tampilan; atribut `hijri_day`, `hijri_month`, `hijri_year`, `hijri_date_arabic`… |
| Bulan Hijriah | `ramadan`, `shawwal`… (ditampilkan terjemahannya) | otomasi Ramadan |
| Bulan berikutnya | bulan Hijriah berikutnya | atribut `month_<bulan>`: tanggal mulai |
| Peristiwa | hari besar berikutnya | atribut `next_event_name`, `next_event_date`, `event_<peristiwa>`; sejak 2.3 `next_event_start`, `next_event_end` (malam dimulai saat Magrib sehari sebelumnya) dan `next_event_night` |
| Waktu makruh (sensor biner) | aktif saat waktu makruh | atribut `current`: `tulu`, `istiwa`, atau `ghurub` |
| Arah kiblat | derajat dari utara | |
| Hari besar Islam (kalender) | hari besar dan awal bulan | kalender Home Assistant |
| Menit menuju berbuka, Menit menuju imsak | menit menuju Magrib dan imsak berikutnya, setiap hari | hitung mundur untuk Ramadan, puasa sunah, dan qada; atribut `time`, `date`, `ramadan`, `recommended`, `reasons`, `forbidden` |
| Puasa haram (sensor biner) | aktif pada dua hari raya dan hari Tasyrik (`kind`: `haram`); dengan opsi *Hitung puasa makruh*, juga pada hari syak (30 Syakban) dan Jumat atau Sabtu tanpa puasa sunah (`kind`: `makruh`) | atribut `reason`, `kind`, `tomorrow`, `next_date`, `next_reason`, `upcoming` (hari terlarang berikutnya, sekitar setahun ke depan) |
| Jumat | waktu salat Jumat berikutnya (waktu yang diatur, atau Zuhur) | pengingat hari Jumat |
| Puasa sunah (sensor biner) | aktif jika puasa hari ini sunah: Senin, Kamis, Ayyamul Bidh, Tasua, Asyura, awal Zulhijah, Arafah, enam hari Syawal | atribut `reasons`, `tomorrow`, `tomorrow_reasons`; nonaktif saat Ramadan dan pada hari terlarang berpuasa (Id, Tasyrik) |
| Ramadan (sensor biner) | aktif selama Ramadan, sejak Magrib malam sebelumnya jika hari dimulai saat Magrib | atribut `day`, `last_ten_nights`, `fasting_today`, `fasting_tomorrow` |
| Malam mulia (sensor biner) | aktif dari Magrib sampai Subuh pada Lailatulqadar, Nisfu Syakban, Isra Mikraj, sepuluh malam terakhir (dan malam ganjil jika diaktifkan) | atribut `name` |
| Azan, Ikamah (entitas peristiwa) | terpicu setiap azan dan ikamah | atribut `event_type`: `fajr`… `isha`, `jumua` pada hari Jumat |

Waktu salat adalah *timestamp* sungguhan: pakai langsung dalam pemicu
« waktu » (`at: sensor.…_fajr`), dengan selisih jika perlu.

## 5. Bahasa nama Hijriah

Pengaturan **Bahasa nama bulan dan peristiwa** menentukan bahasa **status**
sensor Tanggal Hijriah, Bulan berikutnya, Peristiwa, dan kalender:
Indonesia, Inggris, Prancis, atau Arab (bawaan: bahasa Home Assistant).
Contoh dalam bahasa Arab: `21 جمادى الآخرة 1448 هـ`.

**Atribut** tetap dalam bahasa Inggris agar otomasi tidak bergantung pada
bahasa, dan nama Arab selalu ada di `hijri_date_arabic`,
`hijri_month_arabic`, dan `next_event_arabic`.

> Dalam otomasi, gunakan sensor **Bulan Hijriah** (`ramadan`) atau atribut,
> jangan status tanggal yang sudah diterjemahkan.

## 6. Otomasi: azan dan lainnya

Ganti `muslim_calendar` dengan nama perangkat Anda pada ID entitas
(Pengaturan → Entitas). Untuk file audio, unggah di **Media → Media lokal**
(folder `media/` Home Assistant).

### Azan diputar oleh integrasi (2.7, tanpa otomasi)

Di pengaturan lokasi (⋮ → **Konfigurasi ulang**), buka bagian **Azan**:
pilih **pemutar**, **azan** (dan, jika ingin, **azan Subuh** yang berbeda)
dari media Anda, serta **volume** (0 mempertahankan volume pemutar; jika
tidak, volume dikembalikan setelah azan selesai).

Setiap kolom menerima **beberapa berkas**: salah satunya dipilih acak
setiap kali. **Azan Subuh** … **Azan Jumat** memberi salat azannya sendiri,
dan **Panggilan ikamah** diputar saat ikamah, dengan sakelar **Panggilan
ikamah Subuh** … **Isya** untuk setiap salat.

Setiap salat punya sakelar **Azan Subuh** … **Azan Isya** (dan **Azan
Jumat**, mati secara bawaan karena Zuhur sudah diputar pada hari Jumat):
matikan salah satunya untuk melewati azan itu. Untuk menguji, jalankan
aksi **Muslim Calendar: Putar azan** (`muslim_calendar.play_adhan`).

Speaker yang mendukung pengumuman (Sonos, Music Assistant, ESPHome, Google
Cast…) menjeda musiknya lalu melanjutkannya. Pemutar lain yang sedang
memutar akan dijeda, dan tetap dijeda.

### Aksi di setiap waktu salat (3.0, tanpa otomasi)

Di halaman integrasi, **Tambah aksi salat** membuat sebuah aturan:
**lokasi**, **salat** (Subuh, Terbit, Zuhur, Asar, Magrib, Isya, atau
Jumat), **momen**, dan **aksi**. Momennya adalah azan, ikamah (untuk lima
salat), atau **sebelum atau sesudah salat** dengan **selisih** dalam menit
dari azan (−15: seperempat jam sebelum Magrib; 30: Isya + 30 menit). Aksi
ditulis di editor skrip: lampu, adegan, skrip, `automation.turn_on`,
kondisi, jeda… Terbit tidak punya azan, tetapi saat itulah tirai dibuka
atau lampu subuh dimatikan.

Tambahkan aturan sebanyak yang Anda mau, beberapa per salat bila perlu;
masing-masing diubah atau dihapus dari menu ⋮-nya. Aksi berjalan
**bersamaan dengan azan**, di latar belakang: tidak pernah menundanya, dan
aksi yang gagal dicatat di log tanpa menghentikan azan, notifikasi, atau
aksi berikutnya. Dengan **Hanya jika azan salat itu aktif** (dicentang
secara bawaan), sakelar **Azan Subuh** sebuah kamar juga mematikan aksinya.
Seperti peristiwa salat, salat yang lewat saat Home Assistant mati tidak
memicu apa pun saat dinyalakan.

Contoh: menyalakan lampu teras saat Magrib dan mematikannya pada Isya + 30
menit, dua aturan dengan aksi berikut:

```yaml
# Magrib · azan
- action: light.turn_on
  target:
    entity_id: light.teras
# Isya, selisih 30
- action: light.turn_off
  target:
    entity_id: light.teras
```

Variabel templat: `prayer` (`fajr` … `isha`, `shuruq`, `jumua`),
`prayer_name` (nama terjemahan), `prayer_label` (ikon dan nama, misalnya
`🌇 Magrib`), `kind` (`adhan`, `iqamah`, `offset`), `offset`, `time` (waktu
salat), `at` (waktu momen: ikamah, atau salat yang digeser), `location`,
`adhan_enabled`, `hijri_date`, dan `next_prayer` (`prayer`, `name`,
`time`). Jumlah eksekusi, eksekusi terakhir, dan galat terakhir setiap
aturan ada di diagnostik integrasi; setiap eksekusi muncul di buku log
dengan nama aturannya.

> **Tirai dan gorden yang mengikuti matahari** (Adaptive Cover Pro dan
> integrasi serupa): perintah langsung `cover.close_cover` dianggap
> **penimpaan manual**, yang menangguhkan otomatisasi untuk sementara.
> Lewati integrasi tirainya: matikan kontrol otomatisnya lalu tutup, tekan
> tombol "terapkan posisi", atau panggil skrip Anda sendiri yang melakukan
> salah satunya:
>
> ```yaml
> # Magrib · azan: tutup tanpa penimpaan manual
> - action: switch.turn_off          # kontrol otomatis tirai
>   target:
>     entity_id: switch.tirai_ruang_tamu_automatic_control
> - action: cover.close_cover
>   target:
>     entity_id: cover.tirai_ruang_tamu
> # Subuh: serahkan kembali ke otomatisasi
> - action: switch.turn_on
>   target:
>     entity_id: switch.tirai_ruang_tamu_automatic_control
> ```
>
> Nama entitas bergantung pada integrasi tirai Anda.

### Notifikasi teks saat azan (3.0)

Bagian **Notifikasi** di lokasi mengirim pesan saat azan:

- **Entitas notifikasi**: satu atau beberapa entitas `notify` (dikirim
  dengan `notify.send_message`: Telegram, aplikasi seluler, e-mail… jika
  integrasinya membuat entitas notify);
- **Atau sebuah aksi**: skrip Anda sendiri, atau `telegram_bot.send_message`
  dengan opsi; teksnya ada di variabel `message`;
- **Kapan**: azan atau ikamah setiap salat. Bawaan: azan lima salat, tanpa
  Jumat (azan Zuhur sudah berbunyi hari Jumat), dan hanya jika azan salat
  itu aktif;
- **Pesan saat azan** (bawaan
  `🕌 Adhan · {{ prayer_label }} · {{ time.strftime('%H:%M') }}`) dan
  **pesan saat ikamah**, dengan variabel di atas;
- **Tambahkan nama Indonesia dan Malaysia**: `🌌 Fajr (Subuh)`,
  `☀️ Dhuhr (Zuhur)`, `🌙 Isha (Isya)` (jika bahasa nama sudah Indonesia,
  nama tidak diulang);
- **Pengingat sebelum azan** (dalam menit, 0: tidak ada) dan pesannya;
- **Jadwal hari ini pada pukul**: jam untuk mengirim jadwal hari itu dalam
  satu pesan.

Pesan dikirim di latar belakang tanpa menunda azan, dan pengiriman yang
gagal dicoba lagi (3 kali, jeda 10 detik).

### Menjeda TV selama azan (3.0)

Di bagian **Azan**, **Pemutar lain yang dijeda** menjeda setiap pemutar ini
(TV, speaker lain) jika sedang memutar saat azan. Dengan **Lanjutkan
setelah azan**, pemutar itu diputar lagi saat azan selesai (paling lama 7
menit); jika tidak, tetap dijeda dan dilanjutkan secara manual.

### Azan dengan peristiwa salat (paling sederhana)

Setiap azan dan ikamah, integrasi memicu peristiwa `muslim_calendar_prayer`
(`prayer`, `kind`: `adhan` atau `iqamah`, `location`, `time`) dan entitas
peristiwa **Azan** dan **Ikamah** dari lokasi tersebut berubah. Satu otomasi
mencakup semua salat, termasuk Subuh:

```yaml
alias: "Azan"
triggers:
  - trigger: state
    entity_id: event.rumah_azan
    not_from: unavailable
actions:
  - action: media_player.play_media
    target:
      entity_id: media_player.ruang_tamu
    data:
      media_content_id: >-
        media-source://media_source/local/{{ 'adhan_fajr.mp3'
        if trigger.to_state.attributes.event_type == 'fajr' else 'adhan.mp3' }}
      media_content_type: music
```

Dengan peristiwa bus, untuk ikamah di lokasi mana pun:

```yaml
triggers:
  - trigger: event
    event_type: muslim_calendar_prayer
    event_data:
      kind: iqamah
```

### Pengingat puasa pada malam sebelumnya

```yaml
alias: "Puasa sunah besok"
triggers:
  - trigger: time
    at: "21:00:00"
conditions:
  - condition: state
    entity_id: binary_sensor.home_fasting_recommended
    attribute: tomorrow
    state: true
actions:
  - action: notify.notify
    data:
      message: >-
        Puasa dianjurkan besok:
        {{ state_attr('binary_sensor.home_fasting_recommended', 'tomorrow_reasons') | join(', ') }}
```

### Jadwal bulanan dengan `get_times`

Aksi `muslim_calendar.get_times` mengembalikan jadwal satu hari atau lebih
(hingga 366), untuk satu lokasi (`device_id`) atau semua, beserta ikamah,
imsak, tanggal Hijriah, dan Jumat. `muslim_calendar.get_hijri` mengembalikan
tanggal Hijriah suatu hari, peristiwanya, dan apakah puasa dianjurkan.

```yaml
action: muslim_calendar.get_times
data:
  date: "2027-02-01"
  days: 28
response_variable: jadwal
```


### Azan di speaker setiap waktu salat

```yaml
alias: "Azan"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_dhuhr
  - trigger: time
    at: sensor.muslim_calendar_asr
  - trigger: time
    at: sensor.muslim_calendar_maghrib
  - trigger: time
    at: sensor.muslim_calendar_isha
actions:
  - action: media_player.play_media
    target:
      entity_id: media_player.ruang_tamu
    data:
      media_content_id: media-source://media_source/local/azan.mp3
      media_content_type: music
```

Untuk Subuh, buat otomasi kedua dengan azan Subuh (*aṣ-ṣalātu khairun
minan-naum*) dan volume lebih pelan, misalnya dengan menambahkan sebelum
pemutaran:

```yaml
  - action: media_player.volume_set
    target:
      entity_id: media_player.kamar
    data:
      volume_level: 0.25
```

### Menyalakan lampu dan menjeda TV saat azan

```yaml
alias: "Azan: lampu dan TV"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_maghrib
actions:
  - action: light.turn_on
    target:
      entity_id: light.ruang_tamu
  - action: media_player.media_pause
    target:
      entity_id: media_player.televisi
```

### Pengingat 15 menit sebelum salat berikutnya

```yaml
alias: "Salat 15 menit lagi"
triggers:
  - trigger: numeric_state
    entity_id: sensor.muslim_calendar_next_prayer
    attribute: next_prayer_minutes_until
    below: 15
actions:
  - action: notify.notify
    data:
      message: >-
        {{ state_attr('sensor.muslim_calendar_next_prayer', 'next_prayer_name') }}
        {{ state_attr('sensor.muslim_calendar_next_prayer', 'next_prayer_minutes_until') }} menit lagi
```

### Ramadan: bangun untuk sahur

```yaml
alias: "Sahur"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_imsak
    offset: "-00:45:00"
conditions:
  - condition: state
    entity_id: sensor.muslim_calendar_hijri_month
    state: ramadan
actions:
  - action: light.turn_on
    target:
      entity_id: light.dapur
```

### Lampu hias menyala selama Ramadan

```yaml
alias: "Lampu Ramadan"
triggers:
  - trigger: state
    entity_id: sensor.muslim_calendar_hijri_month
actions:
  - action: >-
      {{ 'switch.turn_on' if trigger.to_state.state == 'ramadan' else 'switch.turn_off' }}
    target:
      entity_id: switch.lampu_hias
```

### Terhubung dengan Halaqa

Dengan integrasi [Halaqa](https://github.com/lunarok/ha-halaqa), putar
berulang bagian hafalan 20 menit setelah Subuh:

```yaml
alias: "Hifz setelah Subuh"
triggers:
  - trigger: time
    at: sensor.muslim_calendar_fajr
    offset: "00:20:00"
actions:
  - action: halaqa.play
    data:
      device_id: <perangkat hifz>
```

## 7. Assist: bertanya dengan suara

Tanyakan kepada Assist, dalam bahasa Indonesia, Inggris, Prancis atau Arab:

- "Jam berapa salat Asar?" (juga Subuh, imsak, terbit, Jumat…);
- "Kapan salat berikutnya?";
- "Tanggal hijriah hari ini";
- "Kapan Ramadan?" (juga Idulfitri, Iduladha, Arafah, tahun baru Islam,
  Asyura, Maulid, Isra Mikraj, Nisfu Syakban, Lailatulqadar).

- **Agen lokal Home Assistant**: opsi **Kalimat Assist** (aktif secara
  bawaan) menulis berkas `custom_sentences/<bahasa>/muslim_calendar.yaml`.
  Untuk mengubah kalimat, hapus baris pertama berkas
  (`# Managed by Muslim Calendar`): berkas itu tidak akan diubah lagi.
- **Agen AI** (OpenAI, Anthropic, Google…): tidak perlu apa-apa.

## 8. Pertanyaan umum

**Jadwal berbeda dengan masjid saya.**
Periksa metode perhitungan dan Asar, lalu sesuaikan setiap salat beberapa
menit di **Sesuaikan waktu**.

**Tanggal Hijriah selisih satu hari.**
Gunakan **Selisih tanggal Hijriah** (±1 atau ±2 hari).

**Ramadan (atau Id) diumumkan pada hari lain dari perhitungan.**
Atur bulan itu saja dengan aksi `muslim_calendar.set_month_start` (Alat
pengembang → Aksi): tahun dan bulan Hijriah, serta tanggal 1-nya. Bulan lain
tetap memakai perhitungan; tanpa tanggal, kembali ke perhitungan.

```yaml
action: muslim_calendar.set_month_start
data:
  hijri_year: 1448
  hijri_month: 9
  date: "2027-02-09"
```

**Asar di masjid saya beberapa menit lebih lambat.**
Beberapa jadwal yang diterbitkan memberi Asar 1 sampai 6 menit lebih lambat
tergantung musim, sementara salat lainnya sama. Tambahkan beberapa menit pada
Asar (misalnya +3) di **Sesuaikan waktu**.

**Jadwal mengikuti ponsel tetapi tidak berubah.**
Posisi diikuti secara langsung (mulai perpindahan sekitar 1 km). Pastikan pelacak ponsel memiliki koordinat
(pelacak berbasis zona saja tidak punya).

**Kartu tidak muncul setelah pembaruan.**
Bersihkan cache browser (atau aplikasi seluler).

**Saya bepergian: jadwal mengikuti saya, tetapi jamnya tampak salah.**
Sejak 2.7.2, lokasi yang mengikuti orang atau ponsel (atau koordinat khusus)
memakai zona waktu tempatnya berada, ditentukan secara offline dari posisinya:
harinya, jadwalnya, dan kartu mengikuti jam setempat. Home Assistant tetap
menampilkan sensor waktu dalam zona waktunya sendiri: atribut `local_time`
memberi jam setempat, dengan `time_zone`; kartu dan Assist memakai jam setempat.

---

Metode, atribut lengkap, dan pengembangan: lihat [README](../../README.md).
Ada masalah atau ide? [Buka issue](https://github.com/lunarok/muslim_calendar/issues).
