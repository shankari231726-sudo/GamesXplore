from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for
from models.user import User
from utils.db import get_db_connection

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/registration')
def registration_page():
    """Display registration page"""
    if 'user_id' in session:
        return redirect(url_for('games.main_page'))
    return render_template('registration.html')

@auth_bp.route('/login')
def login_page():
    """Display login page"""
    if 'user_id' in session:
        return redirect(url_for('games.main_page'))
    return render_template('login.html')

@auth_bp.route('/api/register', methods=['POST'])
def register():
    """
    Register a new user
    Expected JSON: {first_name, last_name, email, password}
    """
    try:
        data = request.get_json()
        
        # Get form data
        first_name = data.get('first_name', '').strip()
        last_name = data.get('last_name', '').strip()
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        # Validate all fields present
        if not all([first_name, last_name, email, password]):
            return jsonify({
                'success': False, 
                'message': 'All fields are required'
            }), 400
        
        # Get database connection
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False, 
                'message': 'Database connection failed'
            }), 500
        
        # Create user using User model
        success, message, user_id = User.create(
            connection, 
            first_name, 
            last_name, 
            email, 
            password
        )
        
        connection.close()
        
        if success:
            return jsonify({
                'success': True, 
                'message': message,
                'user_id': user_id
            }), 201
        else:
            return jsonify({
                'success': False, 
                'message': message
            }), 400
    
    except Exception as e:
        return jsonify({
            'success': False, 
            'message': f'Server error: {str(e)}'
        }), 500

@auth_bp.route('/api/login', methods=['POST'])
def login():
    """
    Login user
    Expected JSON: {email, password}
    """
    try:
        data = request.get_json()
        
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        # Validate fields
        if not all([email, password]):
            return jsonify({
                'success': False, 
                'message': 'Email and password are required'
            }), 400
        
        # Get database connection
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False, 
                'message': 'Database connection failed'
            }), 500
        
        # Authenticate user
        success, message, user = User.authenticate(connection, email, password)
        
        connection.close()
        
        if success and user:
            # Create session
            session.clear()
            session['user_id'] = user.id
            session['user_email'] = user.email
            session['user_name'] = user.get_full_name()
            session.permanent = True
            
            return jsonify({
                'success': True,
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'name': user.get_full_name(),
                    'email': user.email
                }
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': message
            }), 401
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500

@auth_bp.route('/api/logout', methods=['POST'])
def logout():
    """Logout user and clear session"""
    session.clear()
    return jsonify({
        'success': True,
        'message': 'Logged out successfully'
    }), 200

@auth_bp.route('/api/check-auth', methods=['GET'])
def check_auth():
    """Check if user is authenticated"""
    if 'user_id' in session:
        return jsonify({
            'authenticated': True,
            'user': {
                'id': session.get('user_id'),
                'name': session.get('user_name'),
                'email': session.get('user_email')
            }
        }), 200
    
    return jsonify({
        'authenticated': False
    }), 200

@auth_bp.route('/api/profile', methods=['GET'])
def get_profile():
    """Get current user profile"""
    if 'user_id' not in session:
        return jsonify({
            'success': False,
            'message': 'Not authenticated'
        }), 401
    
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        user = User.find_by_id(connection, session['user_id'])
        connection.close()
        
        if user:
            return jsonify({
                'success': True,
                'user': user.to_dict()
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500