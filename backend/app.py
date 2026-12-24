import json
import os
import random
import uuid
import math
from datetime import datetime

import requests
from flask import Flask, request, jsonify, session, abort, url_for, send_from_directory, redirect
from flask_cors import CORS
from dotenv import load_dotenv
from requests_oauthlib import OAuth2Session

load_dotenv()

app = Flask(__name__, static_folder='../frontend/build', static_url_path='')
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
CORS(app)

# In-memory storage for demonstration (replace with database in production)
users_db = {}
email_subscribers = []

QUESTIONS_PATH = os.path.join(os.path.dirname(__file__), 'static', 'questions.json')


import sqlite3

def init_db():
    """Initialize the SQLite database with a questions table if it doesn't exist."""
    db_path = os.path.join(os.path.dirname(__file__), 'questions.db')
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY,
            type TEXT NOT NULL,
            question TEXT NOT NULL,
            options TEXT NOT NULL,  -- JSON array of option objects
            correct_answer TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def populate_dummy_questions(num=400000):
    """Populate the DB with dummy questions if fewer than `num` exist."""
    db_path = os.path.join(os.path.dirname(__file__), 'questions.db')
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('SELECT COUNT(*) FROM questions')
    count = cur.fetchone()[0]
    if count >= num:
        conn.close()
        return
    import random, string
    types = ['verbal', 'logic', 'spatial', 'sequence', 'number', 'arithmetic', 'memory', 'general']
    for i in range(count + 1, num + 1):
        q_type = random.choice(types)
        question_text = f'Dummy question {i} of type {q_type}?'
        opts = [
            {'id': 'A', 'text': f'Option A {i}'},
            {'id': 'B', 'text': f'Option B {i}'},
            {'id': 'C', 'text': f'Option C {i}'},
            {'id': 'D', 'text': f'Option D {i}'}
        ]
        correct = random.choice(['A', 'B', 'C', 'D'])
        cur.execute('INSERT INTO questions (id, type, question, options, correct_answer) VALUES (?,?,?,?,?)',
                    (i, q_type, question_text, json.dumps(opts), correct))
    conn.commit()
    conn.close()

def load_questions():
    """Load a random set of 50 ultra-hard questions from the SQLite DB."""
    db_path = os.path.join(os.path.dirname(__file__), 'questions.db')
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('SELECT id, type, question, options, correct_answer FROM questions ORDER BY RANDOM() LIMIT 50')
    rows = cur.fetchall()
    questions = []
    for row in rows:
        q_id, q_type, q_text, opts_json, correct = row
        questions.append({
            'id': q_id,
            'type': q_type,
            'question': q_text,
            'options': json.loads(opts_json),
            'correct_answer': correct
        })
    conn.close()
    return {'questions': questions}

# Initialize DB on startup (400,000 questions already generated)
init_db()



# OAuth provider configuration
OAUTH_CONFIG = {
    'google': {
        'client_id': os.environ.get('GOOGLE_CLIENT_ID'),
        'client_secret': os.environ.get('GOOGLE_CLIENT_SECRET'),
        'authorize_url': 'https://accounts.google.com/o/oauth2/auth',
        'token_url': 'https://oauth2.googleapis.com/token',
        'scope': 'openid email profile',
    },
    'github': {
        'client_id': os.environ.get('GITHUB_CLIENT_ID'),
        'client_secret': os.environ.get('GITHUB_CLIENT_SECRET'),
        'authorize_url': 'https://github.com/login/oauth/authorize',
        'token_url': 'https://github.com/login/oauth/access_token',
        'scope': 'read:user user:email',
    },
    'twitter': {
        'client_id': os.environ.get('TWITTER_CLIENT_ID'),
        'client_secret': os.environ.get('TWITTER_CLIENT_SECRET'),
        'authorize_url': 'https://twitter.com/i/oauth2/authorize',
        'token_url': 'https://api.twitter.com/2/oauth2/token',
        'scope': 'users.read',
    },
}


def provider_credentials(provider):
    """Build the per-provider OAuth config with a redirect URI for this request."""
    config = dict(OAUTH_CONFIG[provider])
    config['redirect_uri'] = url_for(
        'auth_callback', provider=provider, _external=True
    )
    return config


# ---------- Static file serving ----------

@app.route('/')
def index():
    """Serve the React app."""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/test')
def test_route():
    """Serve the test route."""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_react(path):
    """Serve React static files and fall back to index.html for SPA routing."""
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    return send_from_directory(app.static_folder, 'index.html')


# ---------- OAuth ----------

@app.route('/api/auth/<provider>/start')
def auth_start(provider):
    """Initiate the OAuth flow for the given provider."""
    if provider not in OAUTH_CONFIG:
        abort(400, f'Unknown OAuth provider: {provider}')

    config = provider_credentials(provider)

    if not config['client_id'] or not config['client_secret']:
        return jsonify({
            'success': False,
            'error': (
                f'{provider.capitalize()} OAuth not configured. '
                f'Set {provider.upper()}_CLIENT_ID and '
                f'{provider.upper()}_CLIENT_SECRET environment variables.'
            )
        }), 503

    oauth = OAuth2Session(
        client_id=config['client_id'],
        scope=config['scope'],
        redirect_uri=config['redirect_uri']
    )
    authorization_url, state = oauth.authorization_url(config['authorize_url'])
    session[f'oauth_state_{provider}'] = state
    return jsonify({
        'success': True,
        'authorization_url': authorization_url
    })


@app.route('/api/auth/<provider>/callback')
def auth_callback(provider):
    """Handle the OAuth callback for the given provider."""
    if provider not in OAUTH_CONFIG:
        abort(400, f'Unknown OAuth provider: {provider}')

    config = provider_credentials(provider)

    state = session.get(f'oauth_state_{provider}')
    if not state:
        return jsonify({
            'success': False,
            'error': f'OAuth state not found for {provider}. The flow may have expired.'
        }), 400

    oauth = OAuth2Session(
        client_id=config['client_id'],
        client_secret=config['client_secret'],
        state=state,
        redirect_uri=config['redirect_uri']
    )

    try:
        token = oauth.fetch_token(
            token_url=config['token_url'],
            authorization_response=request.url
        )
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'OAuth token fetch failed: {e}'
        }), 400

    user_info = {}
    if provider == 'google':
        google = OAuth2Session(client_id=config['client_id'], token=token, scope=config['scope'])
        resp = google.get('https://openidconnect.googleapis.com/v1/userinfo')
        user_info = resp.json()
    elif provider == 'github':
        github = OAuth2Session(client_id=config['client_id'], token=token, scope=config['scope'])
        resp = github.get('https://api.github.com/user')
        user_info = resp.json()
    elif provider == 'twitter':
        twitter = OAuth2Session(client_id=config['client_id'], token=token, scope=config['scope'])
        resp = twitter.get('https://api.twitter.com/2/users/me')
        user_info = resp.json()

    user_id = str(uuid.uuid4())
    user_data = {
        'id': user_id,
        'name': user_info.get('name') or user_info.get('login') or f'{provider.capitalize()} User',
        'email': user_info.get('email') or f'user@{provider}.com',
        'provider': provider,
    }
    users_db[user_id] = user_data
    session['user_id'] = user_id

    return redirect(url_for('index'))


# ---------- User ----------

@app.route('/api/user')
def get_user():
    """Get current user information."""
    user_id = session.get('user_id')
    if user_id and user_id in users_db:
        return jsonify({'success': True, 'user': users_db[user_id]})
    return jsonify({'success': False, 'error': 'User not authenticated'}), 401


# ---------- Question answering / scoring ----------

WAIS_INDEX_MAP = {
    'verbal': 'vci',
    'logic': 'vci',
    'spatial': 'pri',
    'sequence': 'pri',
    'number': 'wmi',
    'arithmetic': 'wmi',
    'memory': 'wmi',
    'general': 'psi',
}

@app.route('/api/questions')
def get_questions():
    """API endpoint that returns all questions (shuffled)."""
    data = load_questions()
    questions = data['questions']
    shuffled = questions.copy()
    random.shuffle(shuffled)
    session['cat_scores'] = {k: 0 for k in WAIS_INDEX_MAP}
    session['cat_totals'] = {k: 0 for k in WAIS_INDEX_MAP}
    session['current_index'] = 0
    return jsonify({'questions': shuffled})


def calculate_iq(cat_scores, cat_totals):
    """Calculate IQ using IRT-inspired scoring (Deviation IQ formula).
    Updated to weight categories equally by averaging per‑category accuracy.
    """
    if not cat_totals:
        return 100, {}

    # Compute per‑category accuracy percentages
    percentages = []
    for cat, total in cat_totals.items():
        correct = cat_scores.get(cat, 0)
        if total > 0:
            percentages.append(correct / total)
        else:
            percentages.append(0)
    # Average accuracy across categories
    avg_accuracy = sum(percentages) / len(percentages) if percentages else 0

    # Apply logit transformation with scaling as before
    p = avg_accuracy * 0.98 + 0.01
    # Guard against extremes
    p = max(min(p, 0.99), 0.01)
    logit = math.log(p / (1 - p))
    z = logit / 1.81
    iq = 100 + (15 * z)
    iq_score = round(max(40, min(160, iq)))

    # Detailed breakdown per category as percentage correct
    breakdown = {}
    for cat, total in cat_totals.items():
        correct = cat_scores.get(cat, 0)
        breakdown[cat] = round((correct / max(1, total)) * 100, 1)

    return iq_score, breakdown


@app.route('/api/answer', methods=['POST'])
def submit_answer():
    """Process a submitted answer silently."""
    data = request.get_json()
    question_id = data.get('question_id')
    selected_answer = data.get('selected_answer')

    if not question_id or selected_answer is None:
        abort(400, 'Missing required fields')

    # Load a question by ID from the database
    db_path = os.path.join(os.path.dirname(__file__), 'questions.db')
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('SELECT id, type, question, options, correct_answer FROM questions WHERE id = ?', (question_id,))
    row = cur.fetchone()
    conn.close()

    if not row:
        abort(404, 'Question not found')

    q_id, q_type, q_text, opts_json, correct = row
    question = {
        'id': q_id,
        'type': q_type,
        'question': q_text,
        'options': json.loads(opts_json),
        'correct_answer': correct
    }

    cat = question.get('type', 'logic')
    if 'cat_totals' not in session:
        session['cat_totals'] = {k: 0 for k in WAIS_INDEX_MAP}
    if 'cat_scores' not in session:
        session['cat_scores'] = {k: 0 for k in WAIS_INDEX_MAP}
    if 'current_index' not in session:
        session['current_index'] = 0

    if cat not in session['cat_totals']:
        session['cat_totals'][cat] = 0
    if cat not in session['cat_scores']:
        session['cat_scores'][cat] = 0

    is_correct = selected_answer == question['correct_answer']
    session['cat_totals'][cat] += 1
    if is_correct:
        session['cat_scores'][cat] += 1

    session['current_index'] += 1
    return jsonify({
        'success': True,
        'remaining': max(0, 50 - session['current_index']),
        'total': 50
    })


@app.route('/api/result', methods=['POST'])
def submit_result():
    """Process the final test result."""
    data = request.get_json()
    user_name = data.get('user_name', 'Anonymous')
    time_taken = data.get('time_taken', 0)

    cat_scores = session.get('cat_scores', {k: 0 for k in WAIS_INDEX_MAP})
    cat_totals = session.get('cat_totals', {k: 0 for k in WAIS_INDEX_MAP})

    iq_score, breakdown = calculate_iq(cat_scores, cat_totals)

    wai_map = {'vci': 0, 'pri': 0, 'wmi': 0, 'psi': 0}
    for cat, pct in breakdown.items():
        index = WAIS_INDEX_MAP.get(cat, 'vci')
        wai_map[index] = max(wai_map[index], pct)

    result = {
        'user_name': user_name,
        'iq_score': iq_score,
        'weighted_score': round(sum(cat_scores.values()), 2),
        'category_breakdown': breakdown,
        'wai_index': wai_map,
        'time_taken': time_taken,
        'timestamp': datetime.now().isoformat(),
        'total_questions': sum(cat_totals.values()),
    }

    # Cleanup session
    session.pop('cat_scores', None)
    session.pop('cat_totals', None)
    session.pop('current_index', None)

    return jsonify({'success': True, 'result': result})


@app.route('/api/email-signup', methods=['POST'])
def email_signup():
    """Handle newsletter signup."""
    data = request.get_json()
    email = data.get('email', '').strip()
    if not email or '@' not in email:
        return jsonify({'success': False, 'error': 'Invalid email'}), 400

    email_subscribers.append(email)
    return jsonify({'success': True, 'message': 'Successfully subscribed!'})


@app.errorhandler(404)
def not_found(e):
    return jsonify(error=str(e)), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify(error='Internal server error'), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
