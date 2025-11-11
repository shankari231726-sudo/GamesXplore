import mysql.connector
from mysql.connector import Error

class Game:
    def __init__(self, id=None, name=None, description=None, average_rating=0, total_plays=0):
        self.id = id
        self.name = name
        self.description = description
        self.average_rating = average_rating
        self.total_plays = total_plays
    
    @staticmethod
    def get_all(connection):
        """
        Get all games from database
        Returns: list of Game objects
        """
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM games ORDER BY id")
            results = cursor.fetchall()
            cursor.close()
            
            games = []
            for result in results:
                games.append(Game(
                    id=result['id'],
                    name=result['name'],
                    description=result['description'],
                    average_rating=float(result['average_rating']) if result['average_rating'] else 0,
                    total_plays=result['total_plays']
                ))
            
            return games
        
        except Error as e:
            print(f"Error getting games: {e}")
            return []
    
    @staticmethod
    def get_by_id(connection, game_id):
        """
        Get game by ID
        Returns: Game object or None
        """
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM games WHERE id = %s", (game_id,))
            result = cursor.fetchone()
            cursor.close()
            
            if result:
                return Game(
                    id=result['id'],
                    name=result['name'],
                    description=result['description'],
                    average_rating=float(result['average_rating']) if result['average_rating'] else 0,
                    total_plays=result['total_plays']
                )
            return None
        
        except Error as e:
            print(f"Error getting game: {e}")
            return None
    
    @staticmethod
    def get_by_name(connection, name):
        """
        Get game by name
        Returns: Game object or None
        """
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM games WHERE name = %s", (name,))
            result = cursor.fetchone()
            cursor.close()
            
            if result:
                return Game(
                    id=result['id'],
                    name=result['name'],
                    description=result['description'],
                    average_rating=float(result['average_rating']) if result['average_rating'] else 0,
                    total_plays=result['total_plays']
                )
            return None
        
        except Error as e:
            print(f"Error getting game: {e}")
            return None
    
    @staticmethod
    def record_play(connection, user_id, game_id, score=0):
        """
        Record a game play
        Returns: (success: bool, message: str)
        """
        try:
            cursor = connection.cursor()
            
            # Insert game play record
            query = "INSERT INTO game_plays (user_id, game_id, score) VALUES (%s, %s, %s)"
            cursor.execute(query, (user_id, game_id, score))
            
            # Update total plays count
            cursor.execute("UPDATE games SET total_plays = total_plays + 1 WHERE id = %s", (game_id,))
            
            connection.commit()
            cursor.close()
            
            return True, "Game play recorded successfully"
        
        except Error as e:
            return False, f"Error recording game play: {str(e)}"
    
    @staticmethod
    def update_average_rating(connection, game_id):
        """
        Update the average rating for a game based on all feedback
        Returns: (success: bool, new_rating: float or None)
        """
        try:
            cursor = connection.cursor()
            
            # Calculate average rating
            query = """
                UPDATE games 
                SET average_rating = (
                    SELECT COALESCE(AVG(rating), 0) 
                    FROM feedback 
                    WHERE game_id = %s
                )
                WHERE id = %s
            """
            cursor.execute(query, (game_id, game_id))
            connection.commit()
            
            # Get the new rating
            cursor.execute("SELECT average_rating FROM games WHERE id = %s", (game_id,))
            result = cursor.fetchone()
            cursor.close()
            
            if result:
                return True, float(result[0]) if result[0] else 0
            return False, None
        
        except Error as e:
            print(f"Error updating average rating: {e}")
            return False, None
    
    def to_dict(self):
        """Convert game object to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'average_rating': round(self.average_rating, 1),
            'total_plays': self.total_plays
        }