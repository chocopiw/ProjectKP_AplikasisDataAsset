import sqlite3
import functools
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from werkzeug.security import generate_password_hash, check_password_hash
import os
import qrcode
from io import BytesIO

import socket

app = Flask(__name__)
app.secret_key = 'dev_key_rahasia'
app.config['UPLOAD_FOLDER'] = 'static/qrcode'
# Trigger reload: Adding recommendation column logic

# Pastikan folder QR Code ada
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

DATABASE = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def get_recommendation(kondisi):
    if 'Baik' in kondisi:
        return 'Pemeliharaan Rutin'
    elif 'Rusak Ringan' in kondisi:
        return 'Segera Service'
    elif 'Rusak Berat' in kondisi:
        return 'Usul Ganti Baru'
    else:
        return 'Tunggu Perbaikan'

def init_db():
    conn = get_db_connection()
    
    # Tabel Users
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            full_name TEXT,
            nip TEXT,
            department TEXT,
            role TEXT,
            email TEXT
        )
    ''') 
    
    # Tabel Aset
    conn.execute('''
        CREATE TABLE IF NOT EXISTS aset (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kode_aset TEXT NOT NULL UNIQUE,
            nama_aset TEXT NOT NULL,
            jenis_aset TEXT NOT NULL,
            spesifikasi TEXT,
            kondisi TEXT NOT NULL,
            lokasi TEXT NOT NULL,
            jumlah INTEGER NOT NULL,
            tahun_pengadaan INTEGER NOT NULL,
            qr_code TEXT
        )
    ''')
    
    # Buat user admin default jika belum ada
    try:
        conn.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)',
                     ('admin', generate_password_hash('admin123'), 'admin'))
        print("Default admin created.")
    except sqlite3.IntegrityError:
        pass
        
    conn.commit()
    conn.close()

# Inisialisasi database saat aplikasi dijalankan
with app.app_context():
    init_db()

def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return view(**kwargs)
    return wrapped_view

# Removed @app.before_request load_logged_in_user as it's not in the provided snippet and 'g' is removed from imports.

@app.route('/')
def index():
    # Always redirect to login page as per requirement
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db_connection()
    
    # Calculate Stats
    total_assets = conn.execute('SELECT SUM(jumlah) FROM aset').fetchone()[0] or 0
    
    # Assuming 'kondisi' can be 'Baik' (Good) or others (Repair needed)
    # Adjust logic if you use different terms for 'kondisi'
    healthy_assets = conn.execute("SELECT SUM(jumlah) FROM aset WHERE kondisi LIKE 'Baik%'").fetchone()[0] or 0
    repair_assets = total_assets - healthy_assets
    
    # Recent Assets (Proxy for Activity)
    recent_rows = conn.execute('SELECT * FROM aset ORDER BY id DESC LIMIT 5').fetchall()
    recent_assets = []
    for row in recent_rows:
        asset = dict(row)
        asset['rekomendasi'] = get_recommendation(asset['kondisi'])
        recent_assets.append(asset)
    
    conn.close()
    
    return render_template('dashboard.html', 
                           total_assets=total_assets,
                           healthy_assets=healthy_assets,
                           repair_assets=repair_assets,
                           recent_assets=recent_assets)

@app.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash('Selamat Datang! Login Berhasil.', 'success')
            return redirect(url_for('dashboard'))
        
        flash('Username atau Password salah!', 'error')
        
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))





# Context Processor to inject notification counts globally
@app.context_processor
def inject_notifications():
    try:
        conn = get_db_connection()
        # Count assets that are NOT 'Baik' (Good)
        repair_count = conn.execute("SELECT COUNT(*) FROM aset WHERE kondisi != 'Baik'").fetchone()[0]
        conn.close()
        return dict(notification_count=repair_count)
    except:
        return dict(notification_count=0)

@app.route('/aset')
@login_required
def daftar_aset():
    query = request.args.get('q')
    conn = get_db_connection()
    
    if query:
        # Search by Asset Name or Asset Code
        search_filter = f"%{query}%"
        rows = conn.execute('SELECT * FROM aset WHERE nama_aset LIKE ? OR kode_aset LIKE ?', 
                               (search_filter, search_filter)).fetchall()
        flash(f'Showing results for "{query}"')
    else:
        rows = conn.execute('SELECT * FROM aset').fetchall()
    
    aset_list = []
    for row in rows:
        asset = dict(row)
        asset['rekomendasi'] = get_recommendation(asset['kondisi'])
        aset_list.append(asset)
        
    conn.close()
    return render_template('aset_list.html', aset_list=aset_list)

@app.route('/aset/tambah', methods=('GET', 'POST'))
@login_required
def tambah_aset():
    if request.method == 'POST':
        kode_aset = request.form['kode_aset']
        nama_aset = request.form['nama_aset']
        jenis_aset = request.form['jenis_aset']
        spesifikasi = request.form['spesifikasi']
        kondisi = request.form['kondisi']
        lokasi = request.form['lokasi']
        jumlah = int(request.form['jumlah'])
        tahun_pengadaan = int(request.form['tahun_pengadaan'])
        
        conn = get_db_connection()
        try:
            # Otomatis generate kode jika menggunakan placeholder XXXX
            if kode_aset.endswith('XXXX'):
                parts = kode_aset.split('-')
                prefix = parts[0] # Usually SC
                sub = parts[1]   # e.g., RM, HD, KB
                
                # Cari nomor urut terakhir untuk prefiks ini
                # Filter berdasarkan Kategori-Sub-%
                prefix_filter = f"{prefix}-{sub}-%"
                last_record = conn.execute('SELECT kode_aset FROM aset WHERE kode_aset LIKE ? ORDER BY id DESC LIMIT 1', 
                                         (prefix_filter,)).fetchone()
                
                next_num = 1225 # Start with school specific numbering if no records found
                if last_record:
                    try:
                        last_num = int(last_record['kode_aset'].split('-')[-1])
                        next_num = last_num + 1
                    except:
                        pass
                
                kode_aset = f"{prefix}-{sub}-{str(next_num).zfill(4)}"

            cursor = conn.cursor()
            cursor.execute('INSERT INTO aset (kode_aset, nama_aset, jenis_aset, spesifikasi, kondisi, lokasi, jumlah, tahun_pengadaan) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                         (kode_aset, nama_aset, jenis_aset, spesifikasi, kondisi, lokasi, jumlah, tahun_pengadaan))
            
            # Fetch the new ID to generate QR Code
            asset_id = cursor.lastrowid
            
            # Generate QR Code
            # Use LAN IP address for QR code so it can be scanned by mobile devices
            try:
                # Trick to get actual IP address connected to network
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(('10.255.255.255', 1))
                host_ip = s.getsockname()[0]
                s.close()
            except:
                host_ip = '127.0.0.1'
                
            # Construct URL manually with the detected IP using port 5000
            # Change target to 'scan_aset' for mobile view
            qr_data = f"http://{host_ip}:5000{url_for('scan_aset', id=asset_id)}"
            
            qr_filename = f"qr_{asset_id}.png"
            qr_path = os.path.join(app.config['UPLOAD_FOLDER'], qr_filename)
            
            img = qrcode.make(qr_data)
            img.save(qr_path)
            
            # Update asset with QR code path
            cursor.execute('UPDATE aset SET qr_code = ? WHERE id = ?', (qr_filename, asset_id))
            
            conn.commit()
            flash('Data aset berhasil ditambahkan dan QR Code telah dibuat!', 'success')
            return redirect(url_for('daftar_aset'))
        except sqlite3.IntegrityError:
            flash('Error: Kode aset sudah ada!')
        finally:
            conn.close()
            
    return render_template('aset_form.html')

@app.route('/aset/edit/<int:id>', methods=('GET', 'POST'))
@login_required
def edit_aset(id):
    conn = get_db_connection()
    aset = conn.execute('SELECT * FROM aset WHERE id = ?', (id,)).fetchone()
    
    if aset is None:
        conn.close()
        flash('Aset tidak ditemukan.')
        return redirect(url_for('daftar_aset'))

    if request.method == 'POST':
        # kode_aset is not editable as it's UNIQUE and part of the QR code data
        nama_aset = request.form['nama_aset']
        jenis_aset = request.form['jenis_aset']
        spesifikasi = request.form['spesifikasi']
        kondisi = request.form['kondisi']
        lokasi = request.form['lokasi']
        jumlah = int(request.form['jumlah'])
        tahun_pengadaan = int(request.form['tahun_pengadaan'])
        
        error = None

        if not nama_aset: 
            error = 'Nama Aset wajib diisi.'
        
        if error is None:
            try:
                conn.execute('UPDATE aset SET nama_aset = ?, jenis_aset = ?, spesifikasi = ?, kondisi = ?, lokasi = ?, jumlah = ?, tahun_pengadaan = ? WHERE id = ?',
                             (nama_aset, jenis_aset, spesifikasi, kondisi, lokasi, jumlah, tahun_pengadaan, id))
                conn.commit()
                conn.close()
                flash('Data aset berhasil diupdate!', 'success')
                return redirect(url_for('daftar_aset'))
            except sqlite3.IntegrityError:
                error = 'Error updating asset.' 
        
        flash(error)
        conn.close() 
    else:
        conn.close() 

    return render_template('aset_form.html', aset=aset)

@app.route('/aset/hapus/<int:id>')
@login_required
def hapus_aset(id):
    conn = get_db_connection()
    # Optionally delete the QR code file as well
    asset = conn.execute('SELECT qr_code FROM aset WHERE id = ?', (id,)).fetchone()
    if asset and asset['qr_code']:
        qr_path = os.path.join(app.config['UPLOAD_FOLDER'], asset['qr_code'])
        if os.path.exists(qr_path):
            os.remove(qr_path)
            
    conn.execute('DELETE FROM aset WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Data aset berhasil dihapus!', 'success')
    return redirect(url_for('daftar_aset'))
@app.route('/aset/get_next_sequence')
@login_required
def get_next_sequence():
    sub = request.args.get('sub', 'RM')
    prefix = 'SC'
    
    conn = get_db_connection()
    # Format: SC-[SUB]-%
    pattern = f"{prefix}-{sub}-%"
    last_asset = conn.execute('SELECT kode_aset FROM aset WHERE kode_aset LIKE ? ORDER BY kode_aset DESC LIMIT 1', (pattern,)).fetchone()
    conn.close()
    
    if last_asset:
        try:
            last_code = last_asset['kode_aset']
            parts = last_code.split('-')
            last_num = int(parts[-1])
            next_num = str(last_num + 1).zfill(4)
        except:
            next_num = "1225" # Starting with 1225 as per user example
    else:
        next_num = "1225"
        
    return {"next_num": next_num}
@app.route('/aset/detail/<int:id>')
@login_required
def detail_aset(id):
    conn = get_db_connection()
    aset = conn.execute('SELECT * FROM aset WHERE id = ?', (id,)).fetchone()
    conn.close()
    if aset is None:
        flash('Aset tidak ditemukan!')
        return redirect(url_for('dashboard'))
    return render_template('aset_detail.html', aset=aset)

@app.route('/aset/print-preview/<int:id>')
@login_required
def print_preview_aset(id):
    conn = get_db_connection()
    aset = conn.execute('SELECT * FROM aset WHERE id = ?', (id,)).fetchone()
    conn.close()
    if aset is None:
        flash('Aset tidak ditemukan!')
        return redirect(url_for('dashboard'))
    return render_template('aset_print_preview.html', aset=aset)

@app.route('/aset/scan/<int:id>')
def scan_aset(id):
    conn = get_db_connection()
    aset = conn.execute('SELECT * FROM aset WHERE id = ?', (id,)).fetchone()
    conn.close()
    if aset is None:
        return "Aset data not found", 404
    return render_template('aset_mobile_view.html', aset=aset)

@app.route('/qr-management')
@login_required
def qr_management():
    conn = get_db_connection()
    
    # Fetch all assets
    all_assets = conn.execute('SELECT * FROM aset').fetchall()
    
    # Logic Statistics
    total_assets = len(all_assets)
    missing_qr_count = 0
    ready_qr_count = 0
    
    # Process assets to check if QR file physically exists
    assets_data = []
    for row in all_assets:
        aset = dict(row)
        qr_status = 'Missing'
        
        if aset['qr_code']:
            qr_path = os.path.join(app.config['UPLOAD_FOLDER'], aset['qr_code'])
            if os.path.exists(qr_path):
                qr_status = 'Ready'
                ready_qr_count += 1
            else:
                # DB says yes, but file missing
                qr_status = 'Missing' 
                missing_qr_count += 1
        else:
            missing_qr_count += 1
            
        aset['qr_status'] = qr_status
        assets_data.append(aset)
        
    conn.close()
    
    return render_template('qr_management.html', 
                           assets=assets_data,
                           total_assets=total_assets,
                           missing_qr_count=missing_qr_count,
                           ready_qr_count=ready_qr_count)

@app.route('/aset/print-selection')
@login_required
def print_selection():
    conn = get_db_connection()
    assets = conn.execute('SELECT * FROM aset').fetchall()
    conn.close()
    return render_template('print_selection.html', assets=assets)



@app.route('/qr/generate/<int:id>')
@login_required
def generate_single_qr(id):
    conn = get_db_connection()
    aset = conn.execute('SELECT * FROM aset WHERE id = ?', (id,)).fetchone()
    
    if aset:
        try:
            # Re-use generation logic
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                s.connect(('10.255.255.255', 1))
                host_ip = s.getsockname()[0]
                s.close()
            except:
                host_ip = '127.0.0.1'
                
            qr_data = f"http://{host_ip}:5000{url_for('scan_aset', id=id)}"
            qr_filename = f"qr_{id}.png"
            qr_path = os.path.join(app.config['UPLOAD_FOLDER'], qr_filename)
            
            img = qrcode.make(qr_data)
            img.save(qr_path)
            
            conn.execute('UPDATE aset SET qr_code = ? WHERE id = ?', (qr_filename, id))
            conn.commit()
            flash('QR Code berhasil digenerate ulang!', 'success')
        except Exception as e:
            flash(f'Gagal generate QR: {str(e)}')
    else:
        flash('Aset tidak ditemukan!')
        
    conn.close()
    return redirect(url_for('qr_management'))

@app.route('/reports')
@login_required
def reports():
    conn = get_db_connection()
    assets = conn.execute('SELECT * FROM aset ORDER BY jenis_aset, nama_aset').fetchall()
    
    # Calculate detailed stats
    total_assets = len(assets)
    good_assets = 0
    repair_assets = 0
    total_items = 0
    
    processed_assets = []
    for row in assets:
        asset = dict(row)
        # Count items based on 'jumlah' column
        qty = asset['jumlah']
        total_items += qty
        
        # Mapping Rekomendasi
        asset['rekomendasi'] = get_recommendation(asset['kondisi'])
        
        if 'Baik' in asset['kondisi']:
            good_assets += 1
        else:
            repair_assets += 1
            
        processed_assets.append(asset)
        
    conn.close()
    
    return render_template('reports.html',
                           assets=processed_assets,
                           total_assets=total_assets,
                           good_assets=good_assets,
                           repair_assets=repair_assets,
                           total_items=total_items)

@app.route('/settings', methods=('GET', 'POST'))
@login_required
def settings():
    if request.method == 'POST':
        current_password = request.form['current_password']
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']
        
        user_id = session.get('user_id')
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
        
        error = None
        
        if not check_password_hash(user['password'], current_password):
            error = 'Password lama salah!'
        elif new_password != confirm_password:
            error = 'Konfirmasi password baru tidak cocok!'
        
        if error is None:
            conn.execute('UPDATE users SET password = ? WHERE id = ?', 
                         (generate_password_hash(new_password), user_id))
            conn.commit()
            conn.close()
            flash('Password berhasil diubah!')
            return redirect(url_for('dashboard'))
            
            
        flash(error)
        conn.close()
        
    return render_template('settings.html')

@app.route('/settings/backup')
@login_required
def backup_db():
    try:
        # Send the database file as a downloadable attachment
        return send_file(DATABASE, as_attachment=True, download_name='backup_aset_labkom.db')
    except Exception as e:
        flash(f'Gagal backup database: {str(e)}')
        return redirect(url_for('settings'))

@app.route('/qr/regenerate_all')
@login_required
def regenerate_all_qr():
    conn = get_db_connection()
    assets = conn.execute('SELECT * FROM aset').fetchall()
    
    # Detect IP once for the batch
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('10.255.255.255', 1))
        host_ip = s.getsockname()[0]
        s.close()
    except:
        host_ip = '127.0.0.1'
        
    count = 0
    try:
        for row in assets:
            asset_id = row['id']
            # Target URL: /aset/scan/<id>
            qr_data = f"http://{host_ip}:5000{url_for('scan_aset', id=asset_id)}"
            qr_filename = f"qr_{asset_id}.png"
            qr_path = os.path.join(app.config['UPLOAD_FOLDER'], qr_filename)
            
            img = qrcode.make(qr_data)
            img.save(qr_path)
            
            # Ensure DB has correct filename (though it should already)
            conn.execute('UPDATE aset SET qr_code = ? WHERE id = ?', (qr_filename, asset_id))
            count += 1
            
        conn.commit()
        flash(f'Berhasil memperbarui {count} QR Code dengan IP {host_ip}!', 'success')
    except Exception as e:
        flash(f'Gagal meregenerate QR: {str(e)}')
    finally:
        conn.close()
        
    return redirect(url_for('qr_management'))

if __name__ == '__main__':
    # Get local IP to print in console
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('10.255.255.255', 1))
        host_ip = s.getsockname()[0]
        s.close()
        print(f" * App running on: http://{host_ip}:5000 (accessible on LAN)")
    except Exception as e:
        print(" * Could not detect local IP")

    app.run(debug=True, host='0.0.0.0')
