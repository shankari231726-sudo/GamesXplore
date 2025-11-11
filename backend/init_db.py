"""
Database initialization script
Run this file to create the database and tables
"""

import mysql.connector
from mysql.connector import Error
from config import Config

def create_database():
    """Create the database if it doesn't exist"""
    try:
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD
        )
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME}")
        print(f"✓ Database '{Config.DB_NAME}' created successfully")
        cursor.close()
        connection.close()
    except Error as e:
        print(f"✗ Error creating database: {e}")

def create_tables():
    """Create all tables"""
    try:
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME
        )
        cursor = connection.cursor()
        
        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                first_name VARCHAR(100) NOT NULL,
                last_name VARCHAR(100) NOT NULL,
                email VARCHAR(255) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Users table created")
        
        # Games table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS games (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                description TEXT,
                average_rating DECIMAL(3,2) DEFAULT 0.00,
                total_plays INT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        print("✓ Games table created")
        
        # Game plays table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS game_plays (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                game_id INT NOT NULL,
                score INT DEFAULT 0,
                played_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (game_id) REFERENCES games(id)
            )
        """)
        print("✓ Game plays table created")
        
        # Feedback table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                game_id INT NOT NULL,
                rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
                comment TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (game_id) REFERENCES games(id)
            )
        """)
        print("✓ Feedback table created")
        
        connection.commit()
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"✗ Error creating tables: {e}")

def insert_initial_data():
    """Insert initial game data"""
    try:
        connection = mysql.connector.connect(
            host=Config.DB_HOST,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME
        )
        cursor = connection.cursor()
        
        # Check if games already exist
        cursor.execute("SELECT COUNT(*) FROM games")
        count = cursor.fetchone()[0]
        
        if count == 0:
            games = [
                ('Tic Tac Toe', 'Classic strategy game - Get three in a row to win!', 0.0, 0),
                ('Snake', 'Guide the snake to eat food and grow longer!', 0.0, 0),
                ('Hangman', 'Guess the programming word before running out of chances!', 0.0, 0)
            ]
            
            cursor.executemany("""
                INSERT INTO games (name, description, average_rating, total_plays)
                VALUES (%s, %s, %s, %s)
            """, games)
            
            connection.commit()
            print("✓ Initial game data inserted")
        else:
            print("✓ Games already exist")
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"✗ Error inserting data: {e}")

if __name__ == '__main__':
    print("=" * 50)
    print("Initializing GamesXplore Database")
    print("=" * 50)
    
    create_database()
    create_tables()
    insert_initial_data()
    
    print("=" * 50)
    print("✓ Database initialization complete!")
    print("=" * 50)