"""
Application entry point
"""
import os
from app import create_app
from config.database import db, create_tables

# Create Flask app
app = create_app()

if __name__ == '__main__':
    with app.app_context():
        # Create database tables if they don't exist
        create_tables(app)

    # Run the application
    port = int(os.getenv('PORT', 5001))
    app.run(
        host='0.0.0.0',
        port=port,
        debug=app.config['DEBUG']
    )
