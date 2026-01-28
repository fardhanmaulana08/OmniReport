-- Schema untuk database OmniReport
-- Jalankan query ini di MySQL untuk membuat database dan tabel

-- Buat database
CREATE DATABASE IF NOT EXISTS omnireport;
USE omnireport;

-- Tabel untuk menyimpan laporan masyarakat
CREATE TABLE IF NOT EXISTS reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    judul_laporan VARCHAR(255) NOT NULL,
    kategori ENUM('Fasilitas', 'Sampah', 'Lampu', 'Keamanan') NOT NULL,
    deskripsi TEXT,
    foto VARCHAR(255),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    status ENUM('pending', 'in_progress', 'completed') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Tabel untuk admin (opsional, untuk autentikasi lebih kompleks)
CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    nama_lengkap VARCHAR(255),
    role ENUM('admin', 'super_admin') DEFAULT 'admin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert admin default (password: admin123)
INSERT INTO admins (email, password_hash, nama_lengkap, role) VALUES
('admin@omnireport.go.id', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPjYLC2s/zC6', 'Administrator', 'super_admin');

-- Index untuk performa
CREATE INDEX idx_reports_status ON reports(status);
CREATE INDEX idx_reports_kategori ON reports(kategori);
CREATE INDEX idx_reports_created_at ON reports(created_at);
