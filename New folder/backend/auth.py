"""
MediCare Pro — auth.py
Feature: User Registration & Login
Endpoints: /api/auth/register, /api/auth/login, /api/auth/me

Uses:
    - data/users.xlsx as the user database
    - JWT tokens stored in sessionStorage on the frontend
    - bcrypt for password hashing
"""

import hmac
import hashlib
import base64
import json
from datetime import datetime, timedelta, timezone

from flask import Blueprint, request, jsonify, current_app

from db import ExcelDB
from config import Config

auth_bp = Blueprint('auth', __name__)

# ── Excel schema for users ────────────────────────────────────────────────────
USERS_SCHEMA = {
    'user_id':        str,
    'name':           str,
    'email':          str,
    'password_hash':  str,
    'role':           str,   # 'patient' | 'doctor'
    # Patient-specific fields
    'date_of_birth':  str,
    'health_concern': str,
    # Doctor-specific fields
    'license_number': str,
    'specialty':      str,
    # Metadata
    'emergency_name': str,
    'emergency_phone':str,
    'created_at':     str,
    'updated_at':     str,
    'is_active':      str,   # 'true' | 'false'
}

# ── DB instance ───────────────────────────────────────────────────────────────
def _get_db() -> ExcelDB:
    return ExcelDB(
        filepath=Config.USERS_FILE,
        schema=USERS_SCHEMA,
        id_column='user_id',
    )


# ── Password helpers ──────────────────────────────────────────────────────────
def _hash_password(password: str) -> str:
    """Hash a password using PBKDF2-HMAC-SHA256."""
    salt = base64.b64encode(b'medicare_pro_salt').decode()  # In prod: use os.urandom(16)
    dk = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 260000)
    return f"pbkdf2:{base64.b64encode(dk).decode()}"


def _check_password(password: str, stored_hash: str) -> bool:
    """Verify a password against its stored hash."""
    return hmac.compare_digest(_hash_password(password), stored_hash)


# ── JWT helpers (lightweight, no external lib needed) ─────────────────────────
def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b'=').decode()


def _create_token(user_id: str, role: str) -> str:
    """Create a simple signed JWT token."""
    secret = current_app.config['SECRET_KEY'].encode()
    expiry = datetime.now(timezone.utc) + timedelta(hours=Config.JWT_EXPIRY_HOURS)

    header  = _b64url(json.dumps({'alg': 'HS256', 'typ': 'JWT'}).encode())
    payload = _b64url(json.dumps({
        'sub':  user_id,
        'role': role,
        'exp':  int(expiry.timestamp()),
    }).encode())

    sig = _b64url(hmac.new(secret, f"{header}.{payload}".encode(), hashlib.sha256).digest())
    return f"{header}.{payload}.{sig}"


def _verify_token(token: str) -> dict | None:
    """Verify a JWT token. Returns payload dict or None if invalid/expired."""
    try:
        secret = current_app.config['SECRET_KEY'].encode()
        header, payload, sig = token.split('.')

        # Verify signature
        expected_sig = _b64url(
            hmac.new(secret, f"{header}.{payload}".encode(), hashlib.sha256).digest()
        )
        if not hmac.compare_digest(sig, expected_sig):
            return None

        # Decode payload
        padding = 4 - len(payload) % 4
        data = json.loads(base64.urlsafe_b64decode(payload + '=' * padding))

        # Check expiry
        if datetime.now(timezone.utc).timestamp() > data['exp']:
            return None

        return data
    except Exception:
        return None


def require_auth(f):
    """Decorator: protect a route, inject current_user into kwargs."""
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        payload = _verify_token(token)
        if not payload:
            return jsonify({'error': 'Unauthorized'}), 401
        db = _get_db()
        user = db.find_one('user_id', payload['sub'])
        if not user or user.get('is_active') != 'true':
            return jsonify({'error': 'Account not found or disabled'}), 401
        kwargs['current_user'] = user
        return f(*args, **kwargs)
    return decorated


# ── Routes ────────────────────────────────────────────────────────────────────

@auth_bp.post('/register')
def register():
    """POST /api/auth/register — create a new user account."""
    data = request.get_json(silent=True) or {}

    # Validate required fields
    required = ['name', 'email', 'password', 'role']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'Missing required field: {field}'}), 400

    role = data['role']
    if role not in ('patient', 'doctor'):
        return jsonify({'error': 'Role must be patient or doctor'}), 400

    # Role-specific validation
    if role == 'doctor' and not data.get('license_number'):
        return jsonify({'error': 'License number is required for doctors'}), 400

    db = _get_db()

    # Check for duplicate email
    if db.exists('email', data['email'].lower()):
        return jsonify({'error': 'An account with this email already exists'}), 409

    # Build user record
    user_record = {
        'name':           data['name'].strip(),
        'email':          data['email'].strip().lower(),
        'password_hash':  _hash_password(data['password']),
        'role':           role,
        'date_of_birth':  data.get('dob', ''),
        'health_concern': data.get('concern', ''),
        'license_number': data.get('license_number', ''),
        'specialty':      data.get('specialty', ''),
        'emergency_name': data.get('emergency_name', ''),
        'emergency_phone':data.get('emergency_phone', ''),
        'is_active':      'true',
    }

    user = db.insert(user_record)

    # Return token + safe user object (no password hash)
    token = _create_token(user['user_id'], user['role'])
    return jsonify({
        'token': token,
        'user':  _safe_user(user),
    }), 201


@auth_bp.post('/login')
def login():
    """POST /api/auth/login — authenticate a user."""
    data = request.get_json(silent=True) or {}

    email    = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''

    if not email or not password:
        return jsonify({'error': 'Email and password are required'}), 400

    db   = _get_db()
    user = db.find_one('email', email)

    if not user:
        return jsonify({'error': 'Invalid email or password'}), 401
    if user.get('is_active') != 'true':
        return jsonify({'error': 'Account is disabled'}), 403
    if not _check_password(password, user['password_hash']):
        return jsonify({'error': 'Invalid email or password'}), 401

    token = _create_token(user['user_id'], user['role'])
    return jsonify({
        'token': token,
        'user':  _safe_user(user),
    })


@auth_bp.get('/me')
@require_auth
def me(current_user):
    """GET /api/auth/me — return the currently logged-in user."""
    return jsonify({'user': _safe_user(current_user)})


# ── Helpers ───────────────────────────────────────────────────────────────────

def _safe_user(user: dict) -> dict:
    """Return a user dict safe for the frontend (no password hash)."""
    return {
        'user_id':        user.get('user_id'),
        'name':           user.get('name'),
        'email':          user.get('email'),
        'role':           user.get('role'),
        'date_of_birth':  user.get('date_of_birth'),
        'health_concern': user.get('health_concern'),
        'license_number': user.get('license_number'),
        'specialty':      user.get('specialty'),
        'emergency_name': user.get('emergency_name'),
        'emergency_phone':user.get('emergency_phone'),
        'created_at':     user.get('created_at'),
    }
