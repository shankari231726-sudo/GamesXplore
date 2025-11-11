import mysql.connector
from mysql.connector import Error
import bcrypt
import re

class User:
    def __init__(self, id=None, first_name=None, last_name=None, email=None, password=None, created_at=None):
        self.id = id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.password = password
        self.created_at = created_at
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_password(password):
        """
        Validate password strength
        Requirements: min 8 chars, 1 uppercase, 1 lowercase, 1 number
        """
        if len(password) < 8:
            return False, "Password must be at least 8 characters long"
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain at least one uppercase letter"
        if not re.search(r'[a-z]', password):
            return False, "Password must contain at least one lowercase letter"
        if not re.search(r'\d', password):
            return False, "Password must contain at least one number"
        return True, "Valid"
    
    @staticmethod
    def hash_password(password):
        """Hash password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    @staticmethod
    def verify_password(password, hashed_password):
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    @staticmethod
    def create(connection, first_name, last_name, email, password):
        """
        Create a new user in the database
        Returns: (success: bool, message: str, user_id: int or None)
        """
        try:
            # Validate email
            if not User.validate_email(email):
                return False, "Invalid email format", None
            
            # Validate password
            is_valid, msg = User.validate_password(password)
            if not is_valid:
                return False, msg, None
            
            cursor = connection.cursor()
            
            # Check if email already exists
            cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
            if cursor.fetchone():
                cursor.close()
                return False, "Email already registered", None
            
            # Hash password
            hashed_password = User.hash_password(password)
            
            # Insert user
            query = """
                INSERT INTO users (first_name, last_name, email, password) 
                VALUES (%s, %s, %s, %s)
            """
            cursor.execute(query, (first_name, last_name, email, hashed_password))
            connection.commit()
            
            user_id = cursor.lastrowid
            cursor.close()
            
            return True, "User created successfully", user_id
        
        except Error as e:
            return False, f"Database error: {str(e)}", None
    
    @staticmethod
    def find_by_email(connection, email):
        """
        Find user by email
        Returns: User object or None
        """
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
            result = cursor.fetchone()
            cursor.close()
            
            if result:
                return User(
                    id=result['id'],
                    first_name=result['first_name'],
                    last_name=result['last_name'],
                    email=result['email'],
                    password=result['password'],
                    created_at=result['created_at']
                )
            return None
        
        except Error as e:
            print(f"Error finding user: {e}")
            return None
    
    @staticmethod
    def find_by_id(connection, user_id):
        """
        Find user by ID
        Returns: User object or None
        """
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
            result = cursor.fetchone()
            cursor.close()
            
            if result:
                return User(
                    id=result['id'],
                    first_name=result['first_name'],
                    last_name=result['last_name'],
                    email=result['email'],
                    password=result['password'],
                    created_at=result['created_at']
                )
            return None
        
        except Error as e:
            print(f"Error finding user: {e}")
            return None
    
    @staticmethod
    def authenticate(connection, email, password):
        """
        Authenticate user with email and password
        Returns: (success: bool, message: str, user: User or None)
        """
        user = User.find_by_email(connection, email)
        
        if not user:
            return False, "User not registered. Please register first.", None
        
        if User.verify_password(password, user.password):
            return True, "Authentication successful", user
        else:
            return False, "Invalid password", None
    
    def get_full_name(self):
        """Get user's full name"""
        return f"{self.first_name} {self.last_name}"
    
    def to_dict(self):
        """Convert user object to dictionary"""
        return {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email': self.email,
            'created_at': str(self.created_at) if self.created_at else None
        }