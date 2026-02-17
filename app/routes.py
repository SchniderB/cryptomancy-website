from app import app
from decorators import maintenance_required
from flask import render_template, redirect, url_for, flash, request

@app.route('/')
@app.route('/home')
@app.route('/index')
@maintenance_required(app)
def home_page():
    return render_template('index.html')

@app.route('/getStarted')
@maintenance_required(app)
def get_started():
    return render_template('getStarted.html')

@app.route('/aboutUs')
@maintenance_required(app)
def about_us():
    return render_template('aboutUs.html')

@app.route('/contact')
@maintenance_required(app)
def contact_page():
    return render_template('contact.html')

@app.route('/login')
@maintenance_required(app)
def login_page():
    return render_template('login.html')

@app.route('/signup')
@maintenance_required(app)
def signup_page():
    return render_template('signup.html')

@app.route('/terms-of-use')
@maintenance_required(app)
def terms_of_use():
    return render_template('terms-of-use.html')

@app.route('/privacy-policy')
@maintenance_required(app)
def privacy_policy():
    return render_template('privacy-policy.html')

@app.route('/maintenance')
def maintenance():
    if app.config['MAINTENANCE_MODE']:
        return render_template('maintenance.html')
    else:
        flash('Maintenance mode is not enabled.', 'info')
        return redirect(url_for('home_page'))
