# Changelog

Semua perubahan penting pada AIKLIPYT.

## [1.0.9] - 2026-12-01

### Changed
- **Optimasi performa CPU, GPU & RAM (tanpa mengurangi kualitas output):**
  - Deteksi pergantian shot (`core/reframe.py`) melewati stream audio/subtitle (`-an -sn -dn`) dan menjalankan `fps=10,scale=320:-2,scdet=...` sehingga memangkas jumlah frame & piksel secara signifikan.
  - Deteksi wajah YuNet di-cache di memori (`_DETECTOR_CACHE`) agar tidak memuat ulang `.onnx` tiap klip dan dijalankan pada lebar `480px`.
  - Mode latar `blurred` (`core/render.py`) mengecilkan latar ke `180×320` → `gblur=sigma=4` → upscale `bilinear` ke `1080×1920`, jauh lebih ringan dibanding `gblur=sigma=24` di 1080×1920 penuh.
  - Pustaka memakai `preload="none"` pada `<video>` agar membuka sesi berisi banyak klip tidak membuka puluhan koneksi & dekoder paralel; server statis `web/` kini mengirim `ETag` + `304 Not Modified`; retensi riwayat `JOBS` di memori dibatasi 25 job.
  - UI browser menjeda animasi kartu preview subtitle/hook yang berada di luar layar lewat `IntersectionObserver`, menghentikan loop preview ponsel saat tab tidak aktif, menjalankan *shimmer* progress bar hanya saat job berjalan, menghapus `backdrop-filter` topbar & `drop-shadow` ikon aktif, serta menambahkan `contain: layout style` dan `content-visibility: auto`.

### Fixed
- Memperbaiki aturan `@media (prefers-reduced-motion: reduce)` yang sebelumnya memakai wildcard `*` dan tanpa sengaja menghentikan animasi preview 14 gaya subtitle, 11 gaya judul pembuka (hook), serta indikator navigasi di Windows dengan *Animation effects* nonaktif.

## [1.0.8] - 2026-12-01

### Added
- **Animasi navigasi & UI penuh (100% lokal, tanpa library eksternal)**:
  - *Sliding morphing pill* (`.nav-indicator`) dengan kurva *spring* yang mengikuti tab aktif baik di sidebar desktop maupun navbar horizontal mobile, ditambah *magnetic hover pill* (`.nav-hover`).
  - Mikro-animasi vektor SVG khas pada setiap ikon tab navigasi (**Buat**, **Pustaka**, **Pengaturan**, **Tentang**), tilt logo brand, *scroll-aware* topbar glassmorphism, animasi swap breadcrumb, dot status engine bernapas halus, transisi masuk halaman & kartu bertahap (*staggered*), kilau *sheen* tombol utama, *shimmer* progress bar, serta dukungan penuh `prefers-reduced-motion: reduce`.
- Cakupan pengujian meningkat menjadi **156 unit/integration test**.

### Security
- Menolak path jaringan Windows UNC (`\\` / `//`) pada `watermark`, `ffmpeg`, dan `deno` di `_apply_settings`, `core/assets.py`, dan `core/render.py` untuk mencegah kebocoran NTLMv2/SMB.
- Membatasi endpoint `GET /api/watermark` agar hanya melayani file gambar di dalam direktori `data/watermarks`.
- Mendefinisikan `argtypes` dan `restype` eksplisit untuk panggilan Windows DPAPI (`CryptProtectData`, `CryptUnprotectData`, `LocalFree`) di `core/secret.py` agar aman di Python 64-bit.
- Menutup *race condition* (TOCTOU) antara penghapusan sesi (`POST /api/delete`) dan mulai render lewat `pipeline.delete_session()` di bawah lock.

### Fixed
- Pembatalan render ulang (`overwrite=True`) tidak lagi menghapus file klip lama yang sudah valid; tombol **Batalkan** kini juga menghentikan proses `video_info`, `download_subtitle`, `detect_scene_cuts`, loop frame `analyze_reframe`, dan antar-batch terjemahan `bilingual`.
- `translate_groups()` memecah terjemahan `bilingual` per batch 50 baris agar klip panjang hingga 600 detik tidak timeout atau gagal selisih jumlah baris.
- Validasi API key, Base URL, dan model dijalankan sebelum `yt-dlp` mengunduh info/subtitle; `list_models()` memotong akhiran `/chat/completions` agar konsisten dengan `chat()`.
- `analyze_reframe()` memakai durasi klip sebagai fallback saat kontainer WebM/MKV tidak melaporkan `CAP_PROP_FRAME_COUNT`; cache status encoder GPU (`_ENCODER_STATUS`) kini dibedakan per path biner `ffmpeg`.
- `parse_srt()` menghapus tag HTML sebelum `html.unescape()` agar teks dengan `&lt;`/`&gt;` tidak terpotong; `parse_subtitle()` memberi pesan error jelas untuk `.json3` rusak; `session.list_all()` menyaring file MP4 kosong/korup sama seperti `load()`.
- UI: validasi `end - start >= 1` sebelum render, input kosong `Mulai`/`Selesai` tidak lagi berubah menjadi `0`, `pollJob()` mencoba ulang error jaringan sementara hingga 5 kali, dan menghapus sesi di Pustaka ikut membersihkan state sesi aktif di tab Buat.
- Mengizinkan penyajian media hingga `clip_100.mp4`, menambah lock pada `cookies.save()`, membersihkan watermark yatim saat startup, serta menyatukan helper `kill_process_tree()` dan menghapus kode mati.

## [1.0.7] - 2026-11-26

### Added
- **Pemutar sampel YouTube pra-render (`▶ Putar sampel`)** pada kartu highlight di tab Buat: memutar potongan `Mulai`–`Selesai` langsung di panel Preview memakai `youtube-nocookie.com/embed` sebelum merender, mengikuti revisi detik potong secara real-time, dan otomatis berhenti saat ditutup (`Tutup sampel`), pindah tab, ganti URL, atau memulai job.
- **Tombol `Batalkan` job aktif** (`/api/jobs/cancel`) untuk menghentikan proses `ffmpeg` maupun `yt-dlp` (termasuk unduhan latar belakang) secara instan.
- **Edit cepat sebelum render & aksi Pustaka**: ubah detik `Mulai`, `Selesai`, serta `Hook pembuka` tiap highlight langsung sebelum render (`overrides`), tombol **Salin caption** + **Unduh MP4** + tampilan deskripsi klip di Pustaka, header Pengaturan *sticky* dengan simpan otomatis saat berpindah tab, dan flag `run.bat --update` untuk memperbarui `yt-dlp`.

### Changed
- **Akselerasi pipeline render (~2,1x lebih cepat)**: pemotongan `download_section` instan tanpa `--force-keyframes-at-cuts` (`-c copy`), default unduhan `1080p` H.264, *background prefetch* paralel 1 klip ke depan di `_render_worker` selagi klip sebelumnya dianalisis & dirender, `-preset veryfast` pada `h264_qsv`, batas `fps=fps='min(30,source_fps)'`, `flags=bicubic`, serta batas durasi `-t`.
- Cakupan pengujian ditingkatkan menjadi **145 unit/integration test**.

### Security
- Menyesuaikan `Content-Security-Policy` agar hanya mengizinkan `frame-src https://www.youtube-nocookie.com https://www.youtube.com` untuk pratinjau sampel dengan tetap menjaga `frame-ancestors 'none'`, `script-src 'self'`, serta penjaga satu job aktif (`409 Conflict`).

### Fixed
- Deduplikasi *rolling cues* `.vtt` otomatis di `transcript()`, pemangkasan transkrip panjang per baris penuh dengan sampel bagian awal–tengah–akhir, serta penyaringan kata ketat pada rentang klip asli (`clip_start`/`clip_end`) di `slice_words`.
- Prioritas `info["language"]` lalu bahasa Inggris pada pemilih subtitle `auto`, penyimpanan `outputLanguage` di sesi agar mode `bilingual` tidak menerjemahkan `en → en`, penanganan blok `<think>` multi-fence & retry tanpa `temperature` pada provider AI, *cooldown* sementara (bukan mematikan permanen) saat encoder GPU gagal, penyimpanan bertahap `clips.json` + pemulihan `clip_*.mp4` di `session.load`, posisi Hook aman pada mode `split`/`facecam-top`, optimasi ekspresi `crop` dinamis di `_reframe_chain`, deteksi pembicara aktif untuk 3+ wajah & pengukuran gerak bibir frame jarak pendek (~120 ms) di `core/reframe.py`, serta validasi Python ≥ 3.11 di `run.bat`.

## [1.0.6] - 2026-11-24

### Added
- **Smart Auto-Reframe 9:16** untuk mode Layar Penuh (`fill`) di `core/reframe.py`: deteksi pergantian kamera (`scdet`), deteksi wajah & landmark mata/bibir dengan model offline OpenCV Zoo YuNet (`cv2.FaceDetectorYN` di `assets/models/face_detection_yunet_2023mar.onnx`), pelacakan pembicara aktif per shot, upscale tajam `flags=lanczos` + `unsharp`, dan unduhan sumber hingga `2160p`.
- **5 mode framing 9:16 baru** (total 8 mode di Pengaturan): `fill` (Layar Penuh auto-reframe), `split` (Split Podcast atas–bawah), `crop-left` (Crop Kiri), `crop-right` (Crop Kanan), `facecam-top` (Gaming / Reaction dengan pemilih 4 pojok facecam), dan `cinema` (Zoom 4:5), lengkap dengan live preview ponsel.
- **Gaya Judul pembuka `retro-card` (Kartu Retro)** bergaya kartu kuning berbayang dengan animasi ketik dan penyesuaian otomatis margin caption agar tidak bertumpuk.
- **Pemilih gaya huruf subtitle 4 arah** (`Normal`, `Bold`, `KAPITAL`, `KAPITAL + Bold`) lewat kontrol terpadu `captionBold` + `captionUppercase`.
- **128 unit/integration test**, termasuk `tests/test_reframe.py`, verifikasi FFmpeg sungguhan untuk semua mode framing baru, resolusi path cookies, dan pembersihan codebase.

### Security
- Pengerasan hasil audit: validasi DPAPI & penandaan `keyUnreadable`, penghapusan API key tersimpan saat `baseUrl` berubah tanpa key baru, pembersihan file watermark yatim, pembatasan timeout `taskkill /F /T` pada `yt-dlp`, serta sanitasi environment/path.

### Fixed
- Perbaikan 18 temuan audit kualitas & stabilitas: penutupan aman stream/handle proses dan `cv2.VideoCapture`, penulisan atomik konfigurasi/sesi, edge case pemotongan waktu & pengelompokan kata, resolusi path absolut `cookies` di `core/ytdlp.py`, dan peningkatan `bottom_margin` subtitle portrait ke `300` (`alt_margin` `396`) agar aman dari area UI Shorts.

## [1.0.5] - 2026-11-21

### Added
- **10 gaya Judul pembuka (Hook)** yang langsung dirender oleh FFmpeg/ASS: `classic` (Klasik), `card` (Kartu), `quote` (Kutipan), `accent-bar` (Bar Aksen), `cinema` (Sinema), `neon` (Neon Glow), `breaking` (Breaking News), `impact` (Impact Slam), `tape` (Stiker Miring), dan `spotlight` (Sorot).
- **Carousel kartu preview beranimasi** di Pengaturan → Klip, Subtitle & Hook untuk memilih ke-14 gaya subtitle dan ke-10 gaya hook secara visual, lengkap dengan panel **Warna & font** serta **Durasi**.
- **Live preview thumbnail YouTube 9:16 / 16:9** saat menempel URL di tab Buat, mengikuti latar hitam/blur, gaya subtitle, gaya hook, warna aksen, font, dan opsi Bold secara real-time.
- Tombol **Muat highlight** di detail sesi Pustaka untuk memuat ulang daftar highlight sesi lama ke tab Buat tanpa memanggil AI ulang.
- Berkas [LICENSE](LICENSE) (MIT) dan kebijakan keamanan [SECURITY.md](SECURITY.md).

### Security
- Memblokir skema non-`http://`/`https://` pada `core/highlights.py` (`chat()`) dan validasi `baseUrl` di `_apply_settings`.
- Menambahkan header keamanan `X-Frame-Options: DENY`, `Cross-Origin-Resource-Policy: same-origin`, dan `Permissions-Policy`.
- Memisahkan argumen `--` sebelum URL pada pemanggilan `yt-dlp` dan menyimpan `cookies.txt` secara atomik (dengan izin `0600` di POSIX).
- Memperketat `_apply_settings`: whitelist kunci dari `DEFAULTS`, menolak nilai `NaN`/`Infinity`, membatasi `hookSeconds` (`0.5–10` dtk), dan memvalidasi `background`.
- Penjaga sesi aktif (`409 Conflict`) mencegah render ganda dan penghapusan sesi saat render masih berjalan.

### Fixed
- Memotong tumpang tindih waktu kata di `normalize_words` dan akhir grup di `build_ass` agar subtitle tidak lagi menumpuk dan melompat vertikal saat transisi grup.
- Klip yang dimulai di detik `0` (`start_time: 0`) tidak lagi dibuang diam-diam.
- Setelan **Bahasa output default** di Pengaturan kini otomatis tersinkronisasi ke tab Buat saat mencari highlight.
- Parser `.vtt` kini membaca kata pertama sebelum tag `<timestamp>`, memproses cue 1-tag, dan fallback ke `words_from_cues` untuk subtitle `.vtt` manual.
- Gaya `mrbeast` memakai outline hitam pada kata non-aktif (tidak lagi putih di atas outline putih).
- Path relatif untuk watermark/input/output di-resolve absolut sebelum dikirim ke `ffmpeg`, dan `ffmpeg` diberi watchdog timeout agar tidak macet permanen.
- Pemilih subtitle kini mengenali kode wilayah manual (`en-US`, `pt-BR`, `zh-Hans`) dan menormalisasi `"auto"`.
- Render ulang klip yang sudah ada kini mengirim `overwrite: true`, label progres memakai `{urutan}/{total}`, polling job memakai `setTimeout` berantai, dan batas body dinaikkan ke 9 MB sambil mempertahankan format JPEG saat resize watermark.
- Animasi kartu preview tetap berjalan meski Windows mengaktifkan `prefers-reduced-motion`.

## [1.0.4] - 2026-11-19

### Added
- Pilihan **Font subtitle** (13 font bawaan Windows: Arial Black, Arial, Impact, Segoe UI, Bahnschrift, Verdana, Tahoma, Trebuchet MS, Calibri, Georgia, Times New Roman, Comic Sans MS, Consolas) di **Pengaturan → Klip**.
- Toggle **Huruf subtitle tebal (Bold)** untuk mengatur subtitle tebal atau normal.

### Fixed
- Pencarian `ffmpeg.exe` di `core/assets.py` kini mengecek `assets/ffmpeg/` sesuai struktur paket ZIP rilis sebelum fallback ke `ffmpeg/` dan `PATH`.
- Gaya subtitle `hormozi` dan `mrbeast` kini menerapkan outline tebal sejak kata aktif pertama, dan warna merah pada palet `mrbeast` menggunakan kode BGR ASS yang benar.
- File subtitle ASS ditulis per klip (`clip_01.ass`, dst.) alih-alih menimpa `captions.ass` yang sama.
- Transparansi watermark `0%` kini benar-benar melewati overlay watermark alih-alih di-clamp ke 5%.
- Sisa folder sementara di `data/tmp/` dari render yang terhenti dibersihkan otomatis saat server dinyalakan.
- Mode Bilingual tidak lagi memanggil API terjemahan saat caption dimatikan, dan mencatat alasan error terjemahan di log job.
- Fallback thumbnail di Pustaka tidak lagi memakai inline `onerror` yang diblokir CSP, dan class tombol watermark diperbaiki ke `.btn.ghost`.

## [1.0.3] - 2026-11-17

### Added
- Lima gaya subtitle baru: Hormozi (huruf besar tebal), Karaoke (highlight per kata), Iman Gadzhi (minimalis), MrBeast (warna cerah dinamis), dan Bilingual (dua lapis dengan terjemahan AI).
- Terjemahan Bilingual memakai penyedia AI yang sudah terhubung; bahasa tujuannya diatur lewat Bahasa output di Pengaturan.

### Security
- API key tidak lagi ikut terkirim saat penyedia AI mengalihkan permintaan ke alamat lain.
- Respons AI dibatasi 4 MB dan koneksi yang gagal ditutup dengan benar.

### Fixed
- Video bisa di-seek sampai ke ujung: rentang byte negatif kini mengambil bagian akhir, bukan awal file.
- Memulai job baru saat render masih berjalan tidak lagi menggagalkan job pertama.
- Download yang menggantung kini benar-benar berhenti sesuai batas waktunya.
- Klip setengah jadi tidak lagi dipakai ulang pada render berikutnya.
- Penanda waktu 59,999 detik tidak lagi tampil sebagai detik ke-60.
- Tombol tanpa ikon spinner kini tetap menampilkan status "Memproses…"; pilihan klip kembali sinkron setelah render.
- Dua impor berjudul sama dalam satu detik tidak lagi saling menimpa, dan subtitle lama tidak terseret ke unduhan berikutnya.
- Render tidak lagi memakai flag khusus Windows saat dijalankan di sistem lain.

### Changed
- Daftar gaya caption disatukan antara server dan antarmuka; sembilan gaya lama tetap berfungsi apa adanya.

## [1.0.2] - 2026-11-14

### Added
- Pemilih file watermark PNG/JPG dengan upload ke `data/watermarks`, 9 posisi
  watermark, preview 9:16, dan 9 posisi teks kredit.
- Slider transparansi watermark dan teks kredit (0-100%) dengan preview langsung.
- AI diminta mengembalikan jumlah klip yang tepat; hingga 2 panggilan tambahan
  untuk melengkapi klip yang kurang, dengan peringatan jika tetap kurang.

### Fixed
- Preview watermark gagal dibaca karena CSP memblokir URL `blob:`; `img-src`
  sekarang mengizinkan `blob:`.
- Traceback WinError 10053/10054 saat browser menutup atau seek video tidak lagi
  ditampilkan.

### Changed
- Rilis Windows menyertakan ffmpeg 8.0.1 dan deno 2.8.1 beserta lisensi pihak
  ketiga.

## [1.0.1] - 2026-11-13

### Added
- Enam gaya caption ala Wayin: `smart-bg-focus`, `box-highlight`, `word-focus`, `underline-focus`, `outline-focus`, dan `temp-0` (total 9 gaya caption).
- Halaman **Tentang** dengan logo, deskripsi, metadata, dan tautan GitHub/rilis/Figma.
- Logo aplikasi di README, sidebar, dan favicon.

### Changed
- Paket rilis Windows menyertakan ffmpeg 8.0.1 dan deno 2.8.1, plus `THIRD_PARTY_NOTICES.md` dan lisensi.
- README kini portabel (tanpa path lokal) dan menjelaskan paket ZIP.

### Fixed
- Skor highlight memakai empat dimensi berbobot dan menampilkan alasan; tersedia `Pilih skor >= 7`.
- Pemilihan encoder hardware memakai probe encode nyata (NVENC/QSV/AMF) sebelum fallback libx264.

## [1.0.0] - 2026-11-13

Rilis pertama AIKLIPYT: studio klip YouTube lokal dengan AI highlight, caption
karaoke, dan render vertikal 9:16.

### Ditambahkan

- Pipeline dua fase: unduh subtitle, pilih highlight dengan AI, lalu unduh
  bagian video dan render klip.
- UI lokal dengan tab **Buat**, **Pustaka**, dan **Pengaturan**.
- Dukungan provider OpenAI-compatible: OpenAI, Groq, Gemini, OpenRouter, vLLM
  lokal, dan base URL custom.
- Pemilih model dari endpoint `/models` dengan opsi model custom.
- Tiga gaya caption karaoke: **Highlight kata**, **Kotak tebal**, dan
  **Pop membesar**, plus warna aksen caption yang bisa diatur.
- Skor kualitas highlight dari empat dimensi berbobot: hook 35%, emosi 25%,
  kejelasan 20%, dan potensi loop 20%. UI menampilkan alasan skor, urutan
  terbaik, dan tombol **Pilih skor ≥ 7**.
- Reframe vertikal 9:16 dengan latar hitam atau blur, opsi output 16:9.
- Hook di awal klip, teks kredit, dan watermark PNG/JPG.
- Deteksi encoder hardware dengan uji encode nyata: NVENC, QSV, AMF, lalu
  fallback libx264.
- Cookies YouTube opsional yang difilter hanya untuk domain YouTube.
- API key disimpan terenkripsi DPAPI Windows.
- Logo dan favicon AIKLIPYT (play mark + spark AI).

### Diperbaiki

- nvenc tidak lagi dicoba di mesin tanpa GPU NVIDIA; aplikasi memilih encoder
  yang benar-benar bisa dipakai.
- Request POST dari UI tidak lagi ditolak 403 karena validasi Origin.
- Tombol tidak lagi terkunci ketika job highlight/render gagal.
- Encoder hardware yang gagal tidak diulang untuk setiap klip.
- Pemilih model tidak lagi bergantung pada datalist yang sulit dibuka.

### Keamanan

- Tanpa akun, telemetri, atau panggilan ke server AIKLIPYT.
- Server hanya mendengarkan di `127.0.0.1`.
- Filter cookies membuang domain non-YouTube dan cookie Google non-autentikasi.
- Data lokal (`data/`) dan virtualenv tidak disertakan di repository.

### Batasan

- Video harus memiliki subtitle/caption; belum ada fallback Whisper.
- Belum ada face tracking; reframe memakai center crop.
- Belum ada upload Repliz, penjadwalan sosial media, atau billing.
- Skor highlight adalah estimasi AI, bukan prediksi performa nyata.
