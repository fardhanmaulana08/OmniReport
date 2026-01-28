import os
import uuid
import json
from decimal import Decimal
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.utils import secure_filename
from db import execute_query

app = Flask(__name__)
app.secret_key = 'omnireport_secret_key_2026'

# --- KONFIGURASI ---
UPLOAD_FOLDER = os.path.join('static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def json_serial(obj):
    if isinstance(obj, (datetime)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError(f"Type {type(obj)} not serializable")

# --- ROUTES USER (PUBLIK) ---

@app.route('/')
def beranda():
    try:
        total_res = execute_query("SELECT COUNT(*) as total FROM reports", fetch=True)
        total = total_res[0]['total'] if total_res else 0
        categories = execute_query(
            "SELECT kategori, COUNT(*) as count FROM reports GROUP BY kategori ORDER BY count DESC", fetch=True)
        return render_template('beranda.html', total_laporan=total, categories=categories)
    except Exception as e:
        return f"Database Error: {str(e)}", 500

@app.route('/laporan')
def laporan():
    return render_template('laporan.html')

@app.route('/submit-laporan', methods=['POST'])
def submit_laporan():
    try:
        judul = request.form.get('judul')
        kategori = request.form.get('kategori')
        deskripsi = request.form.get('deskripsi')
        whatsapp = request.form.get('whatsapp')
        lat = request.form.get('lat')
        lng = request.form.get('lng')
        file = request.files.get('foto')

        # FIX 1: Inisialisasi variabel filename agar tidak error jika tidak ada foto
        filename = None

        if not judul or not deskripsi or not whatsapp:
            return jsonify({'success': False, 'message': 'Data wajib diisi!'}), 400

        # FIX 2: Proses upload hanya jika file dikirim
        if file and allowed_file(file.filename):
            ext = secure_filename(file.filename).rsplit('.', 1)[1].lower()
            filename = f"{uuid.uuid4()}.{ext}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        # FIX 3: Pastikan jumlah placeholder (%s) sama dengan jumlah variabel yang dikirim
        # Ada 8 Kolom: judul_laporan, kategori, deskripsi, whatsapp, foto, latitude, longitude, status
        query = """
            INSERT INTO reports (judul_laporan, kategori, deskripsi, whatsapp, foto, latitude, longitude, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'pending')
        """
        execute_query(query, (judul, kategori, deskripsi, whatsapp, filename, lat, lng))

        return jsonify({'success': True, 'message': 'Laporan berhasil dikirim!'})
    except Exception as e:
        return jsonify({'success': False, 'message': f"Gagal mengirim: {str(e)}"}), 500

# --- ROUTES STATISTIK ---
@app.route('/statistik')
def statistik():
    total_res = execute_query("SELECT COUNT(*) as total FROM reports", fetch=True)
    total_reports = total_res[0]['total'] if total_res else 0

    category_stats = execute_query(
        "SELECT kategori, COUNT(*) as count FROM reports GROUP BY kategori ORDER BY count DESC",
        fetch=True
    )

    status_stats = execute_query(
        "SELECT status, COUNT(*) as count FROM reports GROUP BY status",
        fetch=True
    )

    trend_stats = execute_query("""
        SELECT DATE(created_at) as tanggal, COUNT(*) as jumlah 
        FROM reports 
        WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)
        GROUP BY DATE(created_at)
        ORDER BY tanggal ASC
    """, fetch=True)

    return render_template('statistik.html',
                           total_reports=total_reports,
                           category_stats=category_stats,
                           status_stats=status_stats,
                           trend_stats=trend_stats)

# --- ROUTES ADMIN ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        if email == 'admin@omnireport.go.id' and password == 'admin123':
            session['admin_logged_in'] = True
            flash("Selamat datang, Admin!", "success")
            return redirect(url_for('admin_dashboard'))
        flash("Email atau password salah!", "danger")
    return render_template('login.html')

@app.route('/admin-dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))

    pending = execute_query("SELECT COUNT(*) as total FROM reports WHERE status='pending'", fetch=True)
    completed = execute_query("SELECT COUNT(*) as total FROM reports WHERE status='completed'", fetch=True)
    recent_reports = execute_query("SELECT * FROM reports ORDER BY created_at DESC LIMIT 5", fetch=True)

    data = {
        'pending_count': pending[0]['total'] if pending else 0,
        'completed_count': completed[0]['total'] if completed else 0,
        'reports': recent_reports
    }
    return render_template('admin-dashboard.html', **data)

@app.route('/admin/peta')
def admin_peta():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))

    reports = execute_query("SELECT * FROM reports WHERE latitude IS NOT NULL", fetch=True)
    reports_json = json.dumps(reports, default=json_serial)
    return render_template('admin-peta.html', reports_json=reports_json)

@app.route('/admin-laporan-list')
def admin_laporan_list():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))

    reports = execute_query("SELECT * FROM reports ORDER BY created_at DESC", fetch=True)
    return render_template('admin-laporan-list.html', reports=reports)

@app.route('/admin/update-status/<int:report_id>', methods=['POST'])
def update_status(report_id):
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "message": "Unauthorized"}), 403

    try:
        query = "UPDATE reports SET status = 'completed' WHERE id = %s"
        execute_query(query, (report_id,))
        return jsonify({"success": True, "message": "Status berhasil diperbarui"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/admin/delete-report/<int:id>', methods=['DELETE', 'POST'])
def delete_report(id):
    if not session.get('admin_logged_in'):
        return jsonify({"success": False, "message": "Unauthorized"}), 403

    try:
        check_query = "SELECT id FROM reports WHERE id = %s"
        record = execute_query(check_query, (id,), fetch=True)

        if not record:
            return jsonify({"success": False, "message": "Data tidak ditemukan"}), 404

        delete_query = "DELETE FROM reports WHERE id = %s"
        execute_query(delete_query, (id,))

        return jsonify({"success": True, "message": "Laporan berhasil dihapus"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    app.run(debug=True, host='0.0.0.0', port=5000)