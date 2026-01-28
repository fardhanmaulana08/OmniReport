# OmniReport - Smart City Citizen Reporting System

OmniReport adalah sistem pelaporan masyarakat untuk masalah kota seperti infrastruktur, penerangan, sanitasi, dan keamanan.

## Fitur

- **Pelaporan Masyarakat**: Form pelaporan dengan kategori, deskripsi, lokasi, dan upload foto
- **Dashboard Admin**: Panel admin untuk mengelola laporan
- **Peta Interaktif**: Visualisasi laporan berdasarkan lokasi
- **Statistik**: Analitik laporan dan status penanganan
- **Responsive Design**: UI modern dengan Bootstrap dan animasi

## Setup dan Instalasi

### 1. Persiapan Database

1. Install MySQL dan pastikan service MySQL berjalan
2. Buat database baru:
```sql
CREATE DATABASE omnireport;
```
3. Import schema database:
```bash
mysql -u root -p omnireport < schema.sql
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Konfigurasi Database

Edit file `db.py` jika perlu menyesuaikan konfigurasi database:
- Host: localhost
- User: root
- Password: (kosong)
- Database: omnireport
- Port: 3308

### 4. Jalankan Aplikasi

```bash
python app.py
```

Aplikasi akan berjalan di `http://localhost:5000`

## Struktur File

```
OmniReport/
├── app.py              # Main Flask application
├── db.py               # Database connection utilities
├── schema.sql          # Database schema
├── requirements.txt    # Python dependencies
├── static/
│   └── uploads/        # Folder untuk upload gambar
├── beranda.html        # Landing page
├── laporan.html        # Form pelaporan
├── statistik.html      # Halaman statistik
├── login.html          # Login admin
├── admin-dashboard.html    # Dashboard admin
├── admin-laporan-list.html # List laporan admin
├── admin-peta.html         # Peta laporan admin
└── detail-laporan.html    # Detail laporan
```

## API Endpoints

### Public Routes
- `GET /` - Beranda
- `GET /laporan` - Form laporan
- `POST /submit-laporan` - Submit laporan baru
- `GET /statistik` - Statistik laporan
- `GET /detail-laporan/<id>` - Detail laporan

### Admin Routes
- `GET /login` - Login admin
- `GET /admin-dashboard` - Dashboard admin
- `GET /admin-laporan-list` - List semua laporan
- `GET /admin-peta` - Peta laporan
- `POST /update-status/<id>` - Update status laporan
- `GET /logout` - Logout admin

### API Routes
- `GET /api/reports` - JSON data semua laporan

## Admin Login

Default credentials:
- Email: `admin@omnireport.go.id`
- Password: `admin123`

## Teknologi

- **Backend**: Flask (Python)
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, Bootstrap 5
- **JavaScript**: Vanilla JS, Leaflet (maps)
- **Icons**: Lucide Icons

## Pengembangan

Untuk development:
1. Aktifkan debug mode di `app.py`
2. Install browser extensions untuk development
3. Gunakan tools seperti Postman untuk testing API

## Lisensi

Proyek ini dibuat untuk keperluan edukasi dan demonstrasi.
