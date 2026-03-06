# Activity Diagrams (PlantUML)

Berikut adalah 7 Activity Diagram yang telah diperbarui. Saya mengubah metode pewarnaan menggunakan `skinparam` agar lebih kompatibel dan tidak menyebabkan error saat rendering.

## 1. Login Admin

```plantuml
@startuml
skinparam swimlane {
    BackgroundColor White
    BorderColor Black
}

title Activity Diagram - Login Admin

|Admin|
start
:Buka Halaman Login;
:Input Username & Password;
:Klik Tombol Login;

|Sistem|
:Validasi Input;
:Cek Username & Password di Database;
if (Data Valid?) then (Ya)
    :Buat Session Login;
    :Redirect ke Dashboard;
else (Tidak)
    :Set Flash Message Error;
    :Redirect kembali ke Login;
endif

|Admin|
if (Login Berhasil?) then (Ya)
    :Masuk ke Dashboard;
    stop
else (Tidak)
    :Melihat Pesan Error;
    stop
endif
@enduml
```

## 2. Tambah Aset & Generate QR

```plantuml
@startuml
skinparam swimlane {
    BackgroundColor White
    BorderColor Black
}

title Activity Diagram - Tambah Aset

|Admin|
start
:Klik Menu "Tambah Aset";
:Isi Form Aset (Kode, Nama, dll);
:Klik Simpan;

|Sistem|
:Terima Data Input;
:Cek Validasi & Duplikasi Kode;
if (Data Valid?) then (Ya)
    :Insert Data Aset ke Database;
    :Generate QR Code (Library qrcode);
    :Simpan File QR (.png) ke Folder;
    :Update Database dengan Path QR;
    :Set Pesan Sukses;
    :Redirect ke Daftar Aset;
else (Tidak)
    :Set Pesan Error;
    :Kembalikan ke Form Tambah;
endif

|Admin|
:Melihat Hasil Simpan/Error;
stop
@enduml
```

## 3. Edit Aset

```plantuml
@startuml
skinparam swimlane {
    BackgroundColor White
    BorderColor Black
}

title Activity Diagram - Edit Aset

|Admin|
start
:Klik Tombol "Edit" pada Aset;

|Sistem|
:Ambil Data Aset berdasarkan ID;
:Tampilkan Form Edit dengan Data Lama;

|Admin|
:Ubah Informasi Aset;
:Klik Update;

|Sistem|
:Validasi Input Baru;
if (Valid?) then (Ya)
    :Update Data di Database;
    :Set Pesan Sukses;
    :Redirect ke Daftar Aset;
else (Tidak)
    :Set Pesan Error;
    :Tampilkan Form Edit Kembali;
endif

|Admin|
:Melihat Daftar Aset Terupdate;
stop
@enduml
```

## 4. Hapus Aset

```plantuml
@startuml
skinparam swimlane {
    BackgroundColor White
    BorderColor Black
}

title Activity Diagram - Hapus Aset

|Admin|
start
:Klik Tombol "Hapus" pada Aset;
:Konfirmasi Delete (Browser Alert);

if (Yakin Hapus?) then (Ya)
    |Sistem|
    :Cari Data Aset & File QR;
    if (File QR Ada?) then (Ya)
        :Hapus File Fisik QR Code;
    else (Tidak)
        :Skip Hapus File;
    endif
    :Delete Row Aset dari Database;
    :Set Pesan Sukses;
    :Redirect ke Daftar Aset;
else (Batal)
    |Admin|
    :Batal Menghapus;
endif

stop
@enduml
```

## 5. Cetak Laporan

```plantuml
@startuml
skinparam swimlane {
    BackgroundColor White
    BorderColor Black
}

title Activity Diagram - Cetak Laporan

|Admin|
start
:Klik Menu "Laporan";

|Sistem|
:Query Semua Data Aset;
:Hitung Statistik (Baik/Rusak);
:Render Halaman Laporan;

|Admin|
:Melihat Preview Laporan;
:Klik Tombol "Cetak Laporan";

|Sistem|
:Trigger window.print();

|Admin|
:Muncul Dialog Print Browser;
:Pilih Printer / Save PDF;
:Konfirmasi Cetak;
stop
@enduml
```

## 6. Scan QR Code

```plantuml
@startuml
skinparam swimlane {
    BackgroundColor White
    BorderColor Black
}

title Activity Diagram - Scan QR Code

|User / Scanner|
start
:Arahkan Kamera ke QR Code Aset;
:Scan Berhasil & Buka URL;

|Sistem|
:Terima Request URL (/aset/scan/<id>);
:Cari Aset ID di Database;
if (Aset Ditemukan?) then (Ya)
    :Render Tampilan Mobile View;
    :Tampilkan Detail Aset;
else (Tidak)
    :Tampilkan Halaman 404;
endif

|User / Scanner|
:Melihat Informasi Detail Aset;
stop
@enduml
```

## 7. Logout

```plantuml
@startuml
skinparam swimlane {
    BackgroundColor White
    BorderColor Black
}

title Activity Diagram - Logout

|Admin|
start
:Klik Menu "Logout";

|Sistem|
:Hapus Session User (Clear);
:Redirect ke Global Root / Login;

|Admin|
:Diarahkan ke Halaman Login;
stop
@enduml
```
