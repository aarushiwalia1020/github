from app import app  # Import your Flask app instance

# This is required for production servers (Gunicorn, uWSGI, etc.)
# The app variable must be directly accessible
if __name__ == "__main__":
    app.config['TEMPLATES_AUTO_RELOAD'] = True
    app.run(debug=True, host='0.0.0.0', port=5000)
