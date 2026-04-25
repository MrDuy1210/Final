-- Drawing App Database Schema
-- MySQL

CREATE DATABASE IF NOT EXISTS drawing_app CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE drawing_app;

CREATE TABLE IF NOT EXISTS users (
    id VARCHAR(36) PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    display_name VARCHAR(100),
    avatar_url VARCHAR(500),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_username (username),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS drawings (
    id VARCHAR(36) PRIMARY KEY,
    user_id VARCHAR(36) NOT NULL,
    name VARCHAR(255) NOT NULL,
    thumbnail_url VARCHAR(500),
    canvas_width DOUBLE DEFAULT 0,
    canvas_height DOUBLE DEFAULT 0,
    background_color VARCHAR(20) DEFAULT '#FFFFFF',
    is_public BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS drawing_points (
    id INT AUTO_INCREMENT PRIMARY KEY,
    drawing_id VARCHAR(36) NOT NULL,
    offset_x DOUBLE NOT NULL,
    offset_y DOUBLE NOT NULL,
    stroke_width DOUBLE DEFAULT 3.0,
    color VARCHAR(20) NOT NULL DEFAULT '#000000',
    is_eraser BOOLEAN DEFAULT FALSE,
    is_separator BOOLEAN DEFAULT FALSE,
    sort_order INT NOT NULL DEFAULT 0,
    INDEX idx_drawing_id (drawing_id),
    INDEX idx_sort_order (sort_order),
    FOREIGN KEY (drawing_id) REFERENCES drawings(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS text_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    drawing_id VARCHAR(36) NOT NULL,
    offset_x DOUBLE NOT NULL,
    offset_y DOUBLE NOT NULL,
    text TEXT NOT NULL,
    color VARCHAR(20) NOT NULL DEFAULT '#000000',
    font_size DOUBLE DEFAULT 24,
    is_emoji BOOLEAN DEFAULT FALSE,
    sort_order INT NOT NULL DEFAULT 0,
    INDEX idx_drawing_id (drawing_id),
    INDEX idx_sort_order (sort_order),
    FOREIGN KEY (drawing_id) REFERENCES drawings(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
