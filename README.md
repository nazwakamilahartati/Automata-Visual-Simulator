# Automata Visual Simulator (DFA & NFA)

Aplikasi web interaktif berbasis browser yang berfungsi untuk memodelkan, memvisualisasikan, dan menguji penerimaan string pada mesin **Finite State Automata** (DFA maupun NFA) secara langkah demi langkah dengan sorotan perubahan *state* secara langsung.
---

## Identitas Mahasiswa

| Keterangan | Detail |
| :--- | :--- |
| **Nama** | Nazwa Kamila Hartati |
| **NIM** | 2595114036 |
| **Kelas** | 1125B |
| **Program Studi** | Teknik Informatika |
| **Mata Kuliah** | Teori Graf dan Otomata |

---

## Deskripsi Program

**Automata Visual Simulator** memvisualisasikan cara kerja mesin otomata hingga menerima (`ACCEPTED`) atau menolak (`REJECTED`) sebuah string uji. Seluruh komputasi Python dijalankan langsung di sisi browser menggunakan teknologi **Stlite (WebAssembly/Pyodide)** sehingga dapat di-hosting secara statis melalui GitHub Pages tanpa memerlukan server backend.

### Fitur Utama
* **Definisi Mesin 5-Tupel (`Q, Σ, δ, q0, F`):** Mendukung input melalui tab **Teks Formal** (`#states`, `#initial`, `#accepting`, `#alphabet`, `#transitions`) maupun **Form Terpandu**, lengkap dengan tombol **Preset DFA** dan **Preset NFA**.
* **Dukungan Penuh DFA & NFA:** Mendeteksi tipe mesin secara otomatis, mendukung multi-transisi (`q0:a>q0,q1`), serta transisi epsilon (`$` / `ε`).
* **Diagram Transisi Grafis Interaktif:** Merender diagram menggunakan Graphviz dengan lingkaran tunggal untuk *state* biasa, lingkaran ganda untuk *state* akhir, panah masuk (`start`) untuk *state* awal, serta panah transisi berlabel simbol input.
* **Kontrol Simulasi Langkah demi Langkah:** Dilengkapi pita pembacaan karakter string dan 4 tombol kontrol utama (**Start / Reset**, **Step Forward**, **Step Backward**, dan **Run All**), serta generator string contoh otomatis (**Diterima**, **Ditolak**, dan **Acak**).
* **Sorotan Visual (Highlighting):** *State* yang sedang aktif disorot secara dinamis berwarna kuning saat simulasi berjalan, hijau saat string diterima (**ACCEPTED**), dan merah saat string ditolak (**REJECTED**).

---

## Petunjuk Penggunaan Program

### 1. Mendefinisikan Mesin (Panel Kiri)
1. Klik **Preset DFA** atau **Preset NFA** untuk memuat contoh mesin siap pakai, atau buat mesin sendiri melalui salah satu tab berikut:
   * **Teks Formal:** Tulis definisi mesin mengikuti blok `#states`, `#initial`, `#accepting`, `#alphabet`, dan `#transitions` (gunakan simbol `$` untuk transisi epsilon `ε`).
   * **Form Terpandu:** Isi kolom **Daftar State**, **State Awal**, **State Akhir**, **Alfabet**, dan **Aturan Transisi** dengan format `asal:simbol>tujuan`.
2. Klik tombol **Buat Automaton** untuk memvalidasi definisi dan memperbarui diagram.

### 2. Menguji String & Mengontrol Simulasi (Panel Tengah)
1. Ketik string uji pada kolom **Masukkan String Uji** lalu klik **Terapkan**, atau gunakan tombol pengisi otomatis (**✅ Diterima**, **❌ Ditolak**, **🎲 Acak**).
2. Gunakan tombol kontrol simulasi:
   * **Step Forward ▶:** Memproses 1 simbol berikutnya pada pita string.
   * **◀ Step Backward:** Mundur 1 langkah ke posisi *state* sebelumnya.
   * **Run All (Selesai):** Menjalankan simulasi langsung hingga karakter terakhir.
   * **Start / Reset:** Mengembalikan simulasi ke *state* awal.

### 3. Membaca Hasil & Diagram (Panel Kanan)
* Perhatikan kartu **Tipe Mesin**, **State Aktif**, dan **State Akhir** di bagian atas diagram.
* Setelah seluruh karakter pada string selesai dibaca, spanduk status akhir akan menampilkan **ACCEPTED (DITERIMA)** jika berhenti di *state* akhir, atau **REJECTED (DITOLAK)** jika berhenti di luar *state* akhir.