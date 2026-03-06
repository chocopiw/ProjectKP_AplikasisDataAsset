# Activity Diagram V2 (Modern Swimlane)

Berikut adalah kode PlantUML untuk Activity Diagram yang telah diperbarui dengan gaya *swimlane* yang memisahkan peran **Admin** dan **Sistem**, sesuai dengan contoh yang Anda berikan.

## 1. Alur Tambah Aset & Generate QR Code

Diagram ini menunjukkan proses penambahan aset baru hingga sistem secara otomatis membuatkan QR Code.

```plantuml
@startuml
skinparam Style strictuml
skinparam SequenceMessageAlignment center

|Admin|
start
:Buka Form Tambah Aset;
:Isi Data Aset
(Nama, Kategori, Jumlah, dll);
:Klik Tombol Simpan;

|Sistem|
:Validasi Kelengkapan Data;
if (Data Valid?) then (Ya)
    :Cek Penomoran Otomatis 
    (Next Sequence);
    :Simpan Data ke Database;
    :Generate QR Code unik 
    berdasarkan ID Aset;
    :Simpan File Gambar QR (.png);
    :Set Pesan Berhasil (Success);
else (Tidak)
    :Set Pesan Error;
    |Admin|
    :Melihat Pesan Kesalahan;
    detach
endif

|Sistem|
:Redirect ke Daftar Aset;

|Admin|
:Melihat Aset Baru di Daftar;
stop
@enduml
```

## 2. Alur Login (Dengan Perbaikan Pop-up)

Diagram ini mencerminkan perbaikan yang baru saja saya lakukan, di mana kesalahan login sekarang memicu pop-up error yang benar.

```plantuml
@startuml
|Admin|
start
:Buka Halaman Login;
:Input Username & Password;
:Klik Login;

|Sistem|
:Verifikasi Kredensial;
if (Kredensial Cocok?) then (Ya)
    :Buat Session User;
    :Redirect ke Dashboard;
    |Admin|
    :Masuk ke Dashboard;
else (Tidak)
    :Set Flash Message Category 'error';
    |Sistem|
    :Tampilkan Pop-up "Login Gagal" 
    (SweetAlert2 Icon Error);
    |Admin|
    :Melihat Pesan Error;
    stop
endif
stop
@enduml
```

## 3. Alur Cetak Laporan

```plantuml
@startuml
|Admin|
start
:Buka Menu Laporan;

|Sistem|
:Ambil Data Aset & 
Hitung Statistik;
:Tampilkan Halaman Laporan;

|Admin|
:Klik Tombol Cetak;

|Sistem|
:Trigger Dialog Cetak Browser;

|Admin|
:Pilih Printer / Simpan PDF;
stop
@enduml
```
