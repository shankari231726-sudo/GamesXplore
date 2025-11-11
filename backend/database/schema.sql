-- GamesXplore Database Schema

-- Drop database if exists (use with caution in production)
-- DROP DATABASE IF EXISTS gamesxplore;

-- Create database
CREATE DATABASE IF NOT EXISTS gamesxplore;

-- Use the database
USE gamesxplore;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Games table
CREATE TABLE IF NOT EXISTS games (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    average_rating DECIMAL(3,2) DEFAULT 0.00,
    total_plays INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Feedback table
CREATE TABLE IF NOT EXISTS feedback (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    game_id INT NOT NULL,
    rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_game_id (game_id),
    INDEX idx_rating (rating)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Game plays table (to track individual game sessions)
CREATE TABLE IF NOT EXISTS game_plays (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    game_id INT NOT NULL,
    score INT DEFAULT 0,
    played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (game_id) REFERENCES games(id) ON DELETE CASCADE,
    INDEX idx_user_game (user_id, game_id),
    INDEX idx_played_at (played_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert default games
INSERT INTO games (name, description) VALUES
('Tic Tac Toe', 'Classic 3x3 grid game - Get three in a row to win!'),
('Snake', 'Navigate the snake to eat food and grow longer without hitting walls'),
('Hangman', 'Guess the word letter by letter before running out of attempts')
ON DUPLICATE KEY UPDATE name=name;

-- Create a view for game statistics
CREATE OR REPLACE VIEW game_statistics AS
SELECT 
    g.id,
    g.name,
    g.description,
    g.average_rating,
    g.total_plays,
    COUNT(DISTINCT f.user_id) as unique_raters,
    COUNT(f.id) as total_ratings
FROM games g
LEFT JOIN feedback f ON g.id = f.game_id
GROUP BY g.id, g.name, g.description, g.average_rating, g.total_plays;

-- Create a view for user statistics
CREATE OR REPLACE VIEW user_statistics AS
SELECT 
    u.id,
    u.first_name,
    u.last_name,
    u.email,
    COUNT(DISTINCT gp.game_id) as games_played,
    COUNT(gp.id) as total_plays,
    COUNT(f.id) as feedbacks_given
FROM users u
LEFT JOIN game_plays gp ON u.id = gp.user_id
LEFT JOIN feedback f ON u.id = f.user_id
GROUP BY u.id, u.first_name, u.last_name, u.email;