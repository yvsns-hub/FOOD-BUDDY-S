import os

# Gunicorn configuration file
# Binds automatically to the PORT environment variable on Render / Cloud platforms
port = os.getenv('PORT', '5000')
bind = f"0.0.0.0:{port}"

# Worker settings
workers = int(os.getenv('WEB_CONCURRENCY', '2'))
threads = 2
timeout = 120
accesslog = '-'
errorlog = '-'
