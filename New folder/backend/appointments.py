"""
MediCare Pro — appointments.py
Feature: Appointment Management
"""

import json
from flask import Blueprint, request, jsonify
from auth import require_auth
from db import ExcelDB
from config import Config

appointments_bp = Blueprint('appointments', __name__)

# ── Excel schema for appointments ─────────────────────────────────────────────
APPT_SCHEMA = {
    'appt_id':    str,
    'user_id':    str,   # Patient ID
    'doctor_id':  str,
    'doctor_name':str,
    'specialty':  str,
    'date':       str,   # YYYY-MM-DD
    'time':       str,   # e.g. "09:30 AM"
    'type':       str,   # 'In-Person' | 'Video Call' | 'Phone'
    'reason':     str,
    'status':     str,   # 'upcoming' | 'cancelled' | 'completed'
    'locality':   str,
    'address':    str,
    'created_at': str,
    'updated_at': str,
}

def _get_db() -> ExcelDB:
    return ExcelDB(
        filepath=Config.APPOINTMENTS_FILE,
        schema=APPT_SCHEMA,
        id_column='appt_id'
    )

# ── Routes ────────────────────────────────────────────────────────────────────

@appointments_bp.get('/')
@require_auth
def list_appointments(current_user):
    """GET /api/appointments — list all appointments for current user."""
    db = _get_db()
    # If the user is a doctor, they might want to see their own appointments?
    # For now, we assume current_user is a patient.
    appts = db.find_all({'user_id': current_user['user_id']})
    
    # Sort by date and time
    appts.sort(key=lambda x: (x['date'], x['time']))
    
    return jsonify({'appointments': appts})


@appointments_bp.post('/')
@require_auth
def create_appointment(current_user):
    """POST /api/appointments — book a new appointment."""
    data = request.get_json(silent=True) or {}
    
    required = ['doctor_id', 'date', 'time']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    # Prepare record
    record = {
        'user_id':     current_user['user_id'],
        'doctor_id':   str(data.get('doctor_id')),
        'doctor_name': data.get('doctor_name', ''),
        'specialty':   data.get('specialty', ''),
        'date':        data.get('date'),
        'time':        data.get('time'),
        'type':        data.get('type', 'In-Person'),
        'reason':      data.get('reason', 'General consultation'),
        'status':      'upcoming',
        'locality':    data.get('locality', ''),
        'address':     data.get('address', ''),
    }

    db = _get_db()
    
    # Simple conflict check: is this doctor already booked at this time?
    existing = db.find_all({
        'doctor_id': record['doctor_id'],
        'date':      record['date'],
        'time':      record['time'],
        'status':    'upcoming'
    })
    if existing:
        return jsonify({'error': 'This time slot is no longer available'}), 409

    appt = db.insert(record)
    return jsonify(appt), 201


@appointments_bp.patch('/<appt_id>/status')
@require_auth
def update_status(current_user, appt_id):
    """PATCH /api/appointments/<id>/status — cancel or complete an appointment."""
    data = request.get_json() or {}
    status = data.get('status')
    
    if status not in ['upcoming', 'cancelled', 'completed']:
        return jsonify({'error': 'Invalid status'}), 400

    db   = _get_db()
    appt = db.find_one('appt_id', appt_id)
    
    if not appt or appt['user_id'] != current_user['user_id']:
        return jsonify({'error': 'Appointment not found'}), 404

    updated_appt = db.update(appt_id, {'status': status})
    return jsonify(updated_appt)


@appointments_bp.delete('/<appt_id>')
@require_auth
def delete_appointment(current_user, appt_id):
    """DELETE /api/appointments/<id> — remove an appointment record."""
    db   = _get_db()
    appt = db.find_one('appt_id', appt_id)
    
    if not appt or appt['user_id'] != current_user['user_id']:
        return jsonify({'error': 'Appointment not found'}), 404
        
    db.delete(appt_id)
    return jsonify({'success': True})
