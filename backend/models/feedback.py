import mysql.connector
from mysql.connector import Error

class Feedback:
    def __init__(self, id=None, user_id=None, game_id=None, rating=None, comment=None, created_at=None):
        self.id = id
        self.user_id = user_id
        self.game_id = game_id
        self.rating = rating
        self.comment = comment
        self.created_at = created_at
    
    @staticmethod
    def create(connection, user_id, game_id, rating, comment=""):
        """
        Create new feedback entry
        Returns: (success: bool, message: str, feedback_id: int or None)
        """
        try:
            # Validate rating
            if not (1 <= rating <= 5):
                return False, "Rating must be between 1 and 5", None
            
            cursor = connection.cursor()
            
            # Insert feedback
            query = """
                INSERT INTO feedback (user_id, game_id, rating, comment) 
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (user_id, game_id, rating, comment))
            connection.commit()
            
            feedback_id = cursor.lastrowid
            cursor.close()
            
            # Update game's average rating
            from .game import Game
            Game.update_average_rating(connection, game_id)
            
            return True, "Feedback submitted successfully", feedback_id
        
        except Error as e:
            return False, f"Database error: {str(e)}", None
    
    @staticmethod
    def get_by_game(connection, game_id, limit=None):
        """
        Get all feedback for a specific game
        Returns: list of Feedback objects
        """
        try:
            cursor = connection.cursor(dictionary=True)
            
            query = """
                SELECT f.*, u.first_name, u.last_name, u.email 
                FROM feedback f
                JOIN users u ON f.user_id = u.id
                WHERE f.game_id = %s
                ORDER BY f.created_at DESC
            """
            
            if limit:
                query += f" LIMIT {limit}"
            
            cursor.execute(query, (game_id,))
            results = cursor.fetchall()
            cursor.close()
            
            feedbacks = []
            for result in results:
                feedback = Feedback(
                    id=result['id'],
                    user_id=result['user_id'],
                    game_id=result['game_id'],
                    rating=result['rating'],
                    comment=result['comment'],
                    created_at=result['created_at']
                )
                feedback.user_name = f"{result['first_name']} {result['last_name']}"
                feedbacks.append(feedback)
            
            return feedbacks
        
        except Error as e:
            print(f"Error getting feedback: {e}")
            return []
    
    @staticmethod
    def get_by_user(connection, user_id):
        """
        Get all feedback submitted by a user
        Returns: list of Feedback objects
        """
        try:
            cursor = connection.cursor(dictionary=True)
            
            query = """
                SELECT f.*, g.name as game_name 
                FROM feedback f
                JOIN games g ON f.game_id = g.id
                WHERE f.user_id = %s
                ORDER BY f.created_at DESC
            """
            
            cursor.execute(query, (user_id,))
            results = cursor.fetchall()
            cursor.close()
            
            feedbacks = []
            for result in results:
                feedback = Feedback(
                    id=result['id'],
                    user_id=result['user_id'],
                    game_id=result['game_id'],
                    rating=result['rating'],
                    comment=result['comment'],
                    created_at=result['created_at']
                )
                feedback.game_name = result['game_name']
                feedbacks.append(feedback)
            
            return feedbacks
        
        except Error as e:
            print(f"Error getting user feedback: {e}")
            return []
    
    @staticmethod
    def get_average_rating(connection, game_id):
        """
        Get average rating for a game
        Returns: float or 0
        """
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT AVG(rating) as avg_rating FROM feedback WHERE game_id = %s", 
                (game_id,)
            )
            result = cursor.fetchone()
            cursor.close()
            
            if result and result[0]:
                return float(result[0])
            return 0.0
        
        except Error as e:
            print(f"Error getting average rating: {e}")
            return 0.0
    
    @staticmethod
    def get_rating_count(connection, game_id):
        """
        Get total number of ratings for a game
        Returns: int
        """
        try:
            cursor = connection.cursor()
            cursor.execute(
                "SELECT COUNT(*) FROM feedback WHERE game_id = %s", 
                (game_id,)
            )
            result = cursor.fetchone()
            cursor.close()
            
            return result[0] if result else 0
        
        except Error as e:
            print(f"Error getting rating count: {e}")
            return 0
    
    def to_dict(self):
        """Convert feedback object to dictionary"""
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'game_id': self.game_id,
            'rating': self.rating,
            'comment': self.comment,
            'created_at': str(self.created_at) if self.created_at else None
        }
        
        # Add optional fields if they exist
        if hasattr(self, 'user_name'):
            data['user_name'] = self.user_name
        if hasattr(self, 'game_name'):
            data['game_name'] = self.game_name
        
        return data