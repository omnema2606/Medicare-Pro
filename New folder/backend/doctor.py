"""
MediCare Pro — doctor.py
Feature: Doctor/Clinician Dashboard
"""

import json
from flask import Blueprint, jsonify
from auth import require_auth
from db import ExcelDB
from config import Config

doctor_bp = Blueprint('doctor', __name__)

@doctor_bp.get('/patients')
@require_auth
def list_patients(current_user):
    """GET /api/doctor/patients — List all patients and their adherence status."""
    if current_user.get('role') != 'doctor':
        return jsonify({'error': 'Unauthorized: Clinician access only'}), 403

    user_db = ExcelDB(Config.USERS_FILE, schema={}, id_column='user_id')
    med_db  = ExcelDB(Config.MEDICATIONS_FILE, schema={}, id_column='med_id')

    # Get all patients
    all_users = user_db.find_all()
    patients = [u for u in all_users if u.get('role') == 'patient']

    clinical_data = []

    for p in patients:
        # Get medications for this patient
        meds = med_db.find_all({'user_id': p['user_id']})
        
        missed_count = 0
        total_meds   = len(meds)
        
        for m in meds:
            log = json.loads(m.get('status_log') or '{}')
            # Count missed doses in the log
            missed_count += list(log.values()).count('missed')

        clinical_data.append({
            'user_id': p['user_id'],
            'name': p['name'],
            'condition': p.get('health_concern', 'General'),
            'total_meds': total_meds,
            'missed_doses': missed_count,
            'status': 'critical' if missed_count > 0 else 'stable'
        })

    return jsonify({'patients': clinical_data})
