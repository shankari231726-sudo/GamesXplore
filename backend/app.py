from flask import Flask, render_template, redirect, url_for, session
from flask_cors import CORS
from config import Config
import os

# Create Flask app
app = Flask(__name__,
            template_folder='../frontend/templates',
            static_folder='../frontend/static')

# Configuration
app.config['SECRET_KEY'] = Config.SECRET_KEY
app.config['SESSION_COOKIE_HTTPONLY'] = Config.SESSION_COOKIE_HTTPONLY
app.config['SESSION_COOKIE_SAMESITE'] = Config.SESSION_COOKIE_SAMESITE

# Enable CORS
CORS(app)

# Import and register blueprints
from routes.auth import auth_bp
from routes.games import games_bp
from routes.feedback import feedback_bp

app.register_blueprint(auth_bp)
app.register_blueprint(games_bp)
app.register_blueprint(feedback_bp)

# Routes for serving HTML pages
@app.route('/')
def index():
    """Redirect to registration page"""
    return redirect(url_for('register_page'))

@app.route('/register')
def register_page():
    """Registration page"""
    return render_template('registration.html')

@app.route('/login')
def login_page():
    """Login page"""
    return render_template('login.html')

@app.route('/main')
def main_page():
    """Main page with games"""
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    return render_template('main.html')

@app.route('/game/tictactoe')
def tictactoe_page():
    """Tic Tac Toe game page"""
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    return render_template('tictactoe.html')

@app.route('/game/snake')
def snake_page():
    """Snake game page"""
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    return render_template('snake.html')

@app.route('/game/hangman')
def hangman_page():
    """Hangman game page"""
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    return render_template('hangman.html')

@app.route('/feedback/<int:game_id>')
def feedback_page(game_id):
    """Feedback page"""
    if 'user_id' not in session:
        return redirect(url_for('login_page'))
    return render_template('feedback.html', game_id=game_id)

# Error handlers
@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    """500 error handler"""
    return render_template('500.html'), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)