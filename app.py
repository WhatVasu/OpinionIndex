import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from models import User, Topic, Vote

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'default_secret_key_if_not_set')

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(user_id)


@app.context_processor
def inject_user():
    return dict(user=current_user)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user, stored_hash = User.get_by_username(username)
        from werkzeug.security import check_password_hash
        
        if user and stored_hash and check_password_hash(stored_hash, password):
            login_user(user)
            flash('Logged in successfully.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid username or password.', 'danger')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
    
        if User.create(username, email, password):
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Username already exists.', 'danger')
            
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    topics = Topic.get_all(active_only=True)
    return render_template('index.html', topics=topics)

@app.route('/vote/<topic_id>', methods=['GET', 'POST'])
@login_required
def vote(topic_id):
    topic = Topic.get_by_id(topic_id)
    if not topic or not topic.get('active_status'):
        flash('Topic not found or inactive.', 'danger')
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        vote_type = request.form.get('vote_type')
        success, message = Vote.cast_vote(current_user.id, topic_id, vote_type)
        if success:
            flash(message, 'success')
            return redirect(url_for('dashboard', topic_id=topic_id))
        else:
            flash(message, 'warning')
            return redirect(url_for('dashboard', topic_id=topic_id))
            
    return render_template('vote.html', topic=topic)

@app.route('/dashboard/<topic_id>')
@login_required
def dashboard(topic_id):
    topic = Topic.get_by_id(topic_id)
    if not topic:
        flash('Topic not found.', 'danger')
        return redirect(url_for('index'))
    return render_template('dashboard.html', topic=topic)

@app.route('/api/results/<topic_id>')
@login_required
def api_results(topic_id):
    results = Vote.get_results(topic_id)
    if results:
        # Convert ObjectId to string for JSON serialization
        results['_id'] = str(results['_id'])
        results['topic_id'] = str(results['topic_id'])
        return jsonify(results)
    return jsonify({"error": "Results not found"}), 404

# ----------------- Admin Routes ----------------- #
def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'Admin':
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/admin', methods=['GET'])
@login_required
@admin_required
def admin():
    topics = Topic.get_all()
    return render_template('admin.html', topics=topics)

@app.route('/admin/topic/new', methods=['POST'])
@login_required
@admin_required
def new_topic():
    title = request.form.get('title')
    description = request.form.get('description')
    if title and description:
        Topic.create(title, description, current_user.id)
        flash('Topic created successfully.', 'success')
    else:
        flash('Title and description are required.', 'danger')
    return redirect(url_for('admin'))

@app.route('/admin/topic/deactivate/<topic_id>', methods=['POST'])
@login_required
@admin_required
def deactivate_topic(topic_id):
    Topic.deactivate(topic_id)
    flash('Topic deactivated.', 'info')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
