import sqlite3
import os
import qrcode
from app import app, get_db_connection
from flask import url_for
import socket

# Dummy Data List
dummy_assets = [
    # Hardware
    {
        'kode': 'HW-001', 'nama': 'PC Lab-01', 'jenis': 'Perangkat Keras (Hardware)',
        'spec': 'Intel Core i5 Gen 10, RAM 8GB, SSD 256GB, Monitor LG 24"',
        'kondisi': 'Baik', 'lokasi': 'Lab Komputer 1', 'jumlah': 1, 'tahun': 2023
    },
    {
        'kode': 'HW-002', 'nama': 'Proyektor Epson', 'jenis': 'Perangkat Keras (Hardware)',
        'spec': 'Epson EB-X400, 3300 Lumens, HDMI/VGA',
        'kondisi': 'Baik', 'lokasi': 'Lab Komputer 1', 'jumlah': 1, 'tahun': 2022
    },
    # Software
    {
        'kode': 'SW-001', 'nama': 'License Windows 10 Pro', 'jenis': 'Perangkat Lunak (Software)',
        'spec': 'Volume License Key (MAK) untuk 20 PC',
        'kondisi': 'Baik', 'lokasi': 'Server Room', 'jumlah': 20, 'tahun': 2023
    },
    {
        'kode': 'SW-002', 'nama': 'Adobe CC Master Collection', 'jenis': 'Perangkat Lunak (Software)',
        'spec': 'Subscription 1 Tahun, All Apps',
        'kondisi': 'Baik', 'lokasi': 'Lab Multimedia', 'jumlah': 5, 'tahun': 2024
    },
    # Network
    {
        'kode': 'NET-001', 'nama': 'Switch Hub TP-Link', 'jenis': 'Jaringan (Network)',
        'spec': 'TP-Link TL-SG1024D 24-Port Gigabit Desktop/Rackmount Switch',
        'kondisi': 'Baik', 'lokasi': 'Rack Server', 'jumlah': 2, 'tahun': 2021
    },
    {
        'kode': 'NET-002', 'nama': 'Router Mikrotik', 'jenis': 'Jaringan (Network)',
        'spec': 'Mikrotik RB750Gr3 hEX',
        'kondisi': 'Dalam Perbaikan', 'lokasi': 'Rack Server', 'jumlah': 1, 'tahun': 2020
    },
    # Furniture
    {
        'kode': 'FUR-001', 'nama': 'Meja Komputer Minimalis', 'jenis': 'Perabotan (Furniture)',
        'spec': 'Meja Particle Board 80x50cm, Warna Beech',
        'kondisi': 'Rusak Ringan', 'lokasi': 'Lab Komputer 1', 'jumlah': 20, 'tahun': 2019
    },
    {
        'kode': 'FUR-002', 'nama': 'Kursi Staff Hidrolik', 'jenis': 'Perabotan (Furniture)',
        'spec': 'Kursi jaring hitam, bisa naik turun',
        'kondisi': 'Baik', 'lokasi': 'Ruang Admin', 'jumlah': 5, 'tahun': 2022
    },
    # Lainnya
    {
        'kode': 'OTH-001', 'nama': 'AC Split Panasonic', 'jenis': 'Lainnya',
        'spec': '2 PK Standard Non-Inverter',
        'kondisi': 'Baik', 'lokasi': 'Lab Komputer 1', 'jumlah': 2, 'tahun': 2020
    },
    {
        'kode': 'OTH-002', 'nama': 'Whiteboard Magnetic', 'jenis': 'Lainnya',
        'spec': 'Ukuran 120x240cm, Gantung',
        'kondisi': 'Kotor', 'lokasi': 'Lab Komputer 2', 'jumlah': 1, 'tahun': 2018
    }
]

def generate_dummy_data():
    print("Mulai mengisi dummy data...")
    
    # Detect IP for QR (Reuse logic)
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('10.255.255.255', 1))
        host_ip = s.getsockname()[0]
        s.close()
    except:
        host_ip = '127.0.0.1'
    
    print(f"Menggunakan Host IP: {host_ip}")

    with app.app_context():
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Ensure directory exists
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        
        count = 0
        for data in dummy_assets:
            try:
                # Insert Data
                cursor.execute('''
                    INSERT INTO aset (kode_aset, nama_aset, jenis_aset, spesifikasi, kondisi, lokasi, jumlah, tahun_pengadaan) 
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (data['kode'], data['nama'], data['jenis'], data['spec'], data['kondisi'], data['lokasi'], data['jumlah'], data['tahun']))
                
                asset_id = cursor.lastrowid
                
                # Generate QR
                # Target URL: /aset/scan/<id>
                # Manually construct URL because url_for might default to localhost in CLI context without request context
                # But here we want the LAN IP.
                # using hardcoded pattern matching the app logic
                qr_url = f"http://{host_ip}:5000/aset/scan/{asset_id}"
                
                qr_filename = f"qr_{asset_id}.png"
                qr_path = os.path.join(app.config['UPLOAD_FOLDER'], qr_filename)
                
                img = qrcode.make(qr_url)
                img.save(qr_path)
                
                # Update DB with QR path
                cursor.execute('UPDATE aset SET qr_code = ? WHERE id = ?', (qr_filename, asset_id))
                
                count += 1
                print(f"[+] Added: {data['nama']} ({data['jenis']})")
                
            except sqlite3.IntegrityError:
                print(f"[-] Skipped (Duplicate Code): {data['kode']}")
            except Exception as e:
                print(f"[!] Error adding {data['nama']}: {e}")
        
        conn.commit()
        conn.close()
    
    print(f"\nSelesai! {count} data dummy berhasil ditambahkan.")

if __name__ == '__main__':
    generate_dummy_data()
