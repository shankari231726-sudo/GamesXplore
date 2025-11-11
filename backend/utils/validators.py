import re
from typing import Tuple

def validate_email(email: str) -> bool:
    """
    Validate email format
    Args: email - Email address string
    Returns: bool - True if valid, False otherwise
    """
    if not email or not isinstance(email, str):
        return False
    
    # Email regex pattern
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    # Check pattern match
    if not re.match(pattern, email):
        return False
    
    # Additional checks
    if len(email) > 100:  # Max length
        return False
    
    if email.count('@') != 1:  # Must have exactly one @
        return False
    
    local_part, domain = email.split('@')
    
    # Local part checks
    if not local_part or len(local_part) > 64:
        return False
    
    # Domain checks
    if not domain or len(domain) < 3:
        return False
    
    if domain.startswith('.') or domain.endswith('.'):
        return False
    
    if '..' in domain:  # No consecutive dots
        return False
    
    return True

def validate_password(password: str) -> Tuple[bool, str]:
    """
    Validate password strength
    Requirements:
    - At least 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one number
    
    Args: password - Password string
    Returns: (is_valid: bool, message: str)
    """
    if not password or not isinstance(password, str):
        return False, "Password is required"
    
    # Check minimum length
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    # Check maximum length
    if len(password) > 128:
        return False, "Password must not exceed 128 characters"
    
    # Check for uppercase letter
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    
    # Check for lowercase letter
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    
    # Check for digit
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    
    # Optional: Check for special character (uncomment if needed)
    # if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
    #     return False, "Password must contain at least one special character"
    
    return True, "Password is valid"

def validate_rating(rating) -> Tuple[bool, str]:
    """
    Validate rating value (must be between 1 and 5)
    Args: rating - Rating value
    Returns: (is_valid: bool, message: str)
    """
    try:
        rating = int(rating)
        if 1 <= rating <= 5:
            return True, "Valid rating"
        return False, "Rating must be between 1 and 5"
    except (ValueError, TypeError):
        return False, "Rating must be a number"

def sanitize_input(text: str, max_length: int = None) -> str:
    """
    Sanitize user input by removing dangerous characters
    Args:
        text - Input text
        max_length - Maximum allowed length
    Returns: Sanitized string
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    # Limit length if specified
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    return text

def validate_name(name: str, field_name: str = "Name") -> Tuple[bool, str]:
    """
    Validate first name or last name
    Args:
        name - Name string
        field_name - Field name for error messages
    Returns: (is_valid: bool, message: str)
    """
    if not name or not isinstance(name, str):
        return False, f"{field_name} is required"
    
    name = name.strip()
    
    if len(name) < 2:
        return False, f"{field_name} must be at least 2 characters long"
    
    if len(name) > 50:
        return False, f"{field_name} must not exceed 50 characters"
    
    # Allow only letters, spaces, hyphens, and apostrophes
    if not re.match(r"^[a-zA-Z\s\-']+$", name):
        return False, f"{field_name} can only contain letters, spaces, hyphens, and apostrophes"
    
    return True, "Valid name"

def validate_game_name(game_name: str) -> bool:
    """
    Validate game name
    Args: game_name - Game name string
    Returns: bool
    """
    valid_games = ['tictactoe', 'snake', 'hangman']
    return game_name.lower() in valid_games