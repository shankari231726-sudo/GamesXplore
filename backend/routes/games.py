from flask import Blueprint, request, jsonify, session, render_template, redirect, url_for
from models.game import Game
from utils.db import get_db_connection

games_bp = Blueprint('games', __name__)

@games_bp.route('/main')
def main_page():
    """Display main page with game cards"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    return render_template('main.html')

@games_bp.route('/game/<game_name>')
def game_page(game_name):
    """Display individual game page"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login_page'))
    
    # Validate game name
    valid_games = ['tictactoe', 'snake', 'hangman']
    if game_name not in valid_games:
        return redirect(url_for('games.main_page'))
    
    return render_template(f'{game_name}.html')

@games_bp.route('/api/games', methods=['GET'])
def get_all_games():
    """Get all available games"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        games = Game.get_all(connection)
        connection.close()
        
        games_list = [game.to_dict() for game in games]
        
        return jsonify({
            'success': True,
            'games': games_list
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500

@games_bp.route('/api/games/<int:game_id>', methods=['GET'])
def get_game(game_id):
    """Get specific game details"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        game = Game.get_by_id(connection, game_id)
        connection.close()
        
        if game:
            return jsonify({
                'success': True,
                'game': game.to_dict()
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Game not found'
            }), 404
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500

@games_bp.route('/api/games/name/<game_name>', methods=['GET'])
def get_game_by_name(game_name):
    """Get game by name"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        game = Game.get_by_name(connection, game_name)
        connection.close()
        
        if game:
            return jsonify({
                'success': True,
                'game': game.to_dict()
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Game not found'
            }), 404
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Server error: {str(e)}'
        }), 500

@games_bp.route('/api/games/<int:game_id>/play', methods=['POST'])
def record_game_play(game_id):
    """Record a game play session"""
    if 'user_id' not in session:
        return jsonify({
            'success': False,
            'message': 'Not authenticated'
        }), 401
    
    try:
        data = request.get_json()
        score = data.get('score', 0)
        
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        success, message = Game.record_play(
            connection, 
            session['user_id'], 
            game_id, 
            score
        )
        
        connection.close()
        
        if success:
            return jsonify({
                'success': True,
                'message': message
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

@games_bp.route('/api/games/<int:game_id>/stats', methods=['GET'])
def get_game_stats(game_id):
    """Get game statistics"""
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({
                'success': False,
                'message': 'Database connection failed'
            }), 500
        
        game = Game.get_by_id(connection, game_id)
        
        if not game:
            connection.close()
            return jsonify({
                'success': False,
                'message': 'Game not found'
            }), 404
        
        # Get additional stats
        from models.feedback import Feedback
        rating_count = Feedback.get_rating_count(connection, game_id)
        
        connection.close()
        
        stats = {
            'game_id': game.id,
            'name': game.name,
            'total_plays': game.total_plays,
            'average_rating': round(game.average_rating, 1),
            'total_ratings': rating_count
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
