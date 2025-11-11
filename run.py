"""
GamesXplore Application Runner
This is the main entry point for the application.
"""

import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import app

if __name__ == '__main__':
    print("=" * 50)
    print("🎮 Starting GamesXplore Server...")
    print("=" * 50)
    print(f"📍 Server running at: http://localhost:5000")
    print(f"📍 Registration: http://localhost:5000/register")
    print(f"📍 Login: http://localhost:5000/login")
    print("=" * 50)
    print("Press CTRL+C to stop the server")
    print("=" * 50)
    
    try:
        app.run(
            host='0.0.0.0',  # Allows access from other devices on network
            port=5000,
            debug=True,      # Enable debug mode for development
            use_reloader=True  # Auto-reload on code changes
        )
    except KeyboardInterrupt:
        print("\n" + "=" * 50)
        print("🛑 Server stopped by user")
        print("=" * 50)
    except Exception as e:
        print("\n" + "=" * 50)
        print(f"❌ Error starting server: {e}")
        print("=" * 50)
        sys.exit(1)