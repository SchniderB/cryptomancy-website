from functools import wraps
from flask import request, redirect, url_for

def maintenance_required(app):
    def decorated_function(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if app.config.get('MAINTENANCE_MODE'):
                return redirect(url_for('maintenance'))
            return f(*args, **kwargs)
        return wrapper
    return decorated_function