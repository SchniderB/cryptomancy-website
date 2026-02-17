from flask import Flask
import secrets, string

app = Flask(__name__)
app.config['MAINTENANCE_MODE'] = False
app.secret_key = ''.join(secrets.choice(string.ascii_letters + string.digits + string.punctuation) for _ in range(32))  # Generate a random secret key of a certain length
from app import routes
