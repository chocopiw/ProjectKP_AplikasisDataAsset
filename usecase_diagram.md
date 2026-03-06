# Use Case Diagram (PlantUML)

Berikut adalah kode **PlantUML** untuk Use Case Diagram, yang telah disesuaikan agar **persis** dengan gambar yang Anda kirimkan (termasuk "Login").

```plantuml
@startuml
left to right direction
actor "Kepala Laboratorium" as Admin

package "Sistem Manajemen Aset Laboratorium Komputer" {
    usecase "Login" as UC_Login
    usecase "Mengelola Dashboard" as UC_Dash
    
    usecase "Mengelola Data Aset" as UC_Aset
    usecase "Melihat Asset List" as UC_Aset_List
    usecase "Detail Data Aset" as UC_Aset_Detail
    
    usecase "Mengelola QR Code Aset" as UC_QR
    usecase "Scan QR Code" as UC_QR_Scan
    usecase "Generate QR Code" as UC_QR_Gen
    
    usecase "Mengelola Laporan" as UC_Lapor
    usecase "Cetak Laporan" as UC_Lapor_Print
    usecase "Melihat Laporan" as UC_Lapor_View
    
    usecase "Logout" as UC_Logout
}

' Relasi Utama (Sesuai Gambar)
Admin --> UC_Login
Admin --> UC_Dash
Admin --> UC_Aset
Admin --> UC_QR
Admin --> UC_Lapor
Admin --> UC_Logout

' Relasi Include/Detail
UC_Aset ..> UC_Aset_List : <<include>>
UC_Aset ..> UC_Aset_Detail : <<include>>

UC_QR ..> UC_QR_Scan : <<include>>
UC_QR ..> UC_QR_Gen : <<include>>

UC_Lapor ..> UC_Lapor_Print : <<include>>
UC_Lapor ..> UC_Lapor_View : <<include>>
@enduml
```
