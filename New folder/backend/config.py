"""
MediCare Pro — config.py
Application configuration and constants.
Edit this file to change paths, secrets, or settings.
"""

import os
from pathlib import Path

# Project root = one level above /backend/
BASE_DIR = Path(__file__).resolve().parent.parent


class Config:
    # ── Server ────────────────────────────────────────────────────────────────
    HOST  = os.getenv('HOST',  '0.0.0.0')
    PORT  = int(os.getenv('PORT', 5000))
    DEBUG = os.getenv('DEBUG', 'true').lower() == 'true'

    # ── Security ──────────────────────────────────────────────────────────────
    # Change SECRET_KEY in production! Use a long random string or env var.
    SECRET_KEY     = os.getenv('SECRET_KEY', 'CHANGE_ME_IN_PRODUCTION_use_a_long_random_string')
    JWT_EXPIRY_HOURS = int(os.getenv('JWT_EXPIRY_HOURS', 24))

    # ── CORS ──────────────────────────────────────────────────────────────────
    # List of allowed frontend origins
    CORS_ORIGINS = os.getenv('CORS_ORIGINS', 'http://localhost:3000,http://127.0.0.1:5500').split(',')

    # ── Data directory (Excel files) ──────────────────────────────────────────
    DATA_DIR = Path(os.getenv('DATA_DIR', str(BASE_DIR / 'data')))

    # ── Excel file paths ──────────────────────────────────────────────────────
    # Each feature gets its own Excel file.
    # Add new paths here when you add a new feature.
    USERS_FILE       = DATA_DIR / 'users.xlsx'
    VITALS_FILE      = DATA_DIR / 'vitals.xlsx'
    MOOD_FILE        = DATA_DIR / 'mood.xlsx'
    MEDICATIONS_FILE = DATA_DIR / 'medications.xlsx'
    APPOINTMENTS_FILE = DATA_DIR / 'appointments.xlsx'
    # NEW_FEATURE_FILE = DATA_DIR / 'new_feature.xlsx'

    # ── Ensure data directory exists ──────────────────────────────────────────
    DATA_DIR.mkdir(parents=True, exist_ok=True)
