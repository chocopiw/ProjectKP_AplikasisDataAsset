# Class Diagram (PlantUML)

Berikut adalah kode **PlantUML** untuk Class Diagram yang menggambarkan struktur database (Model) dan logika aplikasi (Controller) pada sistem ini.

```plantuml
@startuml
title Class Diagram - Sistem Manajemen Aset Labkom

package "Models (Database)" {
    class User {
        +Integer id
        +String username
        +String password
        +String full_name
        +String nip
        +String department
        +String role
        +String email
    }

    class Aset {
        +Integer id
        +String kode_aset
        +String nama_aset
        +String jenis_aset
        +String spesifikasi
        +String kondisi
        +String lokasi
        +Integer jumlah
        +Integer tahun_pengadaan
        +String qr_code
    }
}

package "Controller (Application Logic)" {
    class AppController {
        +login()
        +register()
        +logout()
        +forgot_password()
        +reset_password()
        +dashboard()
        +daftar_aset()
        +tambah_aset()
        +edit_aset(id)
        +hapus_aset(id)
        +detail_aset(id)
        +scan_aset(id)
        +qr_management()
        +generate_single_qr(id)
        +regenerate_all_qr()
        +reports()
        +settings()
        +backup_db()
    }
}

' Relationships
AppController ..> User : "Mengelola (Auth/User)"
AppController ..> Aset : "Mengelola (CRUD/QR)"

@enduml
```
