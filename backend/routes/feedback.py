from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for
from models.feedback import Feedback
from utils.db import get_db_connection

feedback_bp = Blueprint('feedback', __name__)

@feedback_bp.route('/feedback/<int:game_id>')
def feedback_page(game_id):
    """Display feedback form page"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('feedback.html', game_id=game_id)

@feedback_bp.route('/api/feedback', methods=['POST'])
def submit_feedback():
    """
    Submit feedback for a game
    Expected JSON: {game_id, rating, comment}
    """
    if 'user_id' not in session:
        return jsonify({
            'success': False,
            'message': 'Not authenticated'
        }), 401
    
    try:
        data = request.get_json()
        
        game_id = data.get('game_id')
        rating = data.get('rating')
        comment = data.get('comment', '').strip()
        
        # Validate required fields
        if not game_id or not rating:
            return jsonify({
                'success': False,
                'message': 'Game ID and rating are required'
            }), 400
        
        # Convert rating to int
        try:
            rating = int(rating)
        except (ValueError, TypeError):
            return jsonify({
                'success': False,
                'message': 'Rating must be a number'
            }), 400
        
        # Get database connection
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        # Create feedback
        success, message, feedback_id = Feedback.create(
            connection,
            session['user_id'],
            game_id,
            rating,
            comment
        )
        
        connection.close()
        
        if success:
            return jsonify({
                'success': True,
                'message': message,
                'feedback_id': feedback_id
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

@feedback_bp.route('/api/feedback/game/<int:game_id>', methods=['GET'])
def get_game_feedback(game_id):
    """Get all feedback for a specific game"""
    try:
        # Get limit parameter (optional)
        limit = request.args.get('limit', type=int)
        
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        feedbacks = Feedback.get_by_game(connection, game_id, limit)
        connection.close()
        
        feedback_list = [fb.to_dict() for fb in feedbacks]
        
        return jsonify({
            'success': True,
            'feedbacks': feedback_list,
            'count': len(feedback_list)
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500

@feedback_bp.route('/api/feedback/user', methods=['GET'])
def get_user_feedback():
    """Get all feedback submitted by current user"""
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
        
        feedbacks = Feedback.get_by_user(connection, session['user_id'])
        connection.close()
        
        feedback_list = [fb.to_dict() for fb in feedbacks]
        
        return jsonify({
            'success': True,
            'feedbacks': feedback_list,
            'count': len(feedback_list)
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500

@feedback_bp.route('/api/feedback/<int:feedback_id>', methods=['GET'])
def get_feedback(feedback_id):
    """Get specific feedback by ID"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT f.*, u.first_name, u.last_name, g.name as game_name
            FROM feedback f
            JOIN users u ON f.user_id = u.id
            JOIN games g ON f.game_id = g.id
            WHERE f.id = %s
        """, (feedback_id,))
        
        result = cursor.fetchone()
        cursor.close()
        connection.close()
        
        if result:
            feedback_data = {
                'id': result['id'],
                'user_id': result['user_id'],
                'game_id': result['game_id'],
                'rating': result['rating'],
                'comment': result['comment'],
                'created_at': str(result['created_at']),
                'user_name': f"{result['first_name']} {result['last_name']}",
                'game_name': result['game_name']
            }
            
            return jsonify({
                'success': True,
                'feedback': feedback_data
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Feedback not found'
            }), 404
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500

@feedback_bp.route('/api/feedback/game/<int:game_id>/stats', methods=['GET'])
def get_feedback_stats(game_id):
    """Get feedback statistics for a game"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        # Get average rating and count
        avg_rating = Feedback.get_average_rating(connection, game_id)
        rating_count = Feedback.get_rating_count(connection, game_id)
        
        # Get rating distribution
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT rating, COUNT(*) as count
            FROM feedback
            WHERE game_id = %s
            GROUP BY rating
            ORDER BY rating DESC
        """, (game_id,))
        
        distribution = cursor.fetchall()
        cursor.close()
        connection.close()
        
        stats = {
            'game_id': game_id,
            'average_rating': round(avg_rating, 1),
            'total_ratings': rating_count,
            'rating_distribution': distribution
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500