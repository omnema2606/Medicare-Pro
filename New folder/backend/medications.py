"""
MediCare Pro — medications.py
Feature: Medication Management (My Prescription)
"""

import json
from flask import Blueprint, request, jsonify
from auth import require_auth
from db import ExcelDB
from config import Config

medications_bp = Blueprint('medications', __name__)

# ── Excel schema for medications ─────────────────────────────────────────────
MEDS_SCHEMA = {
    'med_id':         str,
    'user_id':        str,
    'name':           str,
    'image_url':      str,   # Base64 or URL
    'dosage_pattern': str,   # 'Daily' | 'Weekly' | 'Alternate' | 'Monthly'
    'schedule_times': str,   # JSON array: ["08:00", "20:00"]
    'start_date':     str,
    'end_date':       str,
    'reminder_type':  str,   # 'Notification' | 'Alarm'
    'condition':      str,
    'notes':          str,
    'remaining_doses':str,
    'status_log':     str,   # JSON object mapping datetime to status: {"2026-04-25T08:00": "taken"}
    'created_at':     str,
    'updated_at':     str,
}

def _get_db() -> ExcelDB:
    return ExcelDB(
        filepath=Config.MEDICATIONS_FILE,
        schema=MEDS_SCHEMA,
        id_column='med_id'
    )

# ── Routes ────────────────────────────────────────────────────────────────────

@medications_bp.get('/')
@require_auth
def list_medications(current_user):
    """GET /api/medications — list all prescriptions for current user."""
    db = _get_db()
    meds = db.find_all({'user_id': current_user['user_id']})
    
    # Parse JSON strings back to lists/dicts for the frontend
    for m in meds:
        m['schedule_times'] = json.loads(m.get('schedule_times') or '[]')
        m['status_log']     = json.loads(m.get('status_log') or '{}')
        
    return jsonify({'medications': meds})


@medications_bp.post('/')
@require_auth
def create_medication(current_user):
    """POST /api/medications — add a new prescription."""
    data = request.get_json(silent=True) or {}
    
    if not data.get('name'):
        return jsonify({'error': 'Medicine name is required'}), 400

    # Prepare record
    record = {
        'user_id':        current_user['user_id'],
        'name':           data.get('name'),
        'image_url':      data.get('image_url', ''),
        'dosage_pattern': data.get('dosage_pattern', 'Daily'),
        'schedule_times': json.dumps(data.get('schedule_times', [])),
        'start_date':     data.get('start_date', ''),
        'end_date':       data.get('end_date', ''),
        'reminder_type':  data.get('reminder_type', 'Notification'),
        'condition':      data.get('condition', ''),
        'notes':          data.get('notes', ''),
        'remaining_doses':str(data.get('remaining_doses', 0)),
        'status_log':     json.dumps({}),
    }

    db = _get_db()
    med = db.insert(record)
    return jsonify(med), 201


@medications_bp.patch('/<med_id>/status')
@require_auth
def update_status(current_user, med_id):
    """PATCH /api/medications/<id>/status — mark a dose as taken/missed."""
    data = request.get_json() or {}
    time_slot = data.get('time_slot') # ISO string
    status    = data.get('status')    # 'taken' | 'missed'
    
    if not time_slot or not status:
        return jsonify({'error': 'time_slot and status required'}), 400

    db  = _get_db()
    med = db.find_one('med_id', med_id)
    
    if not med or med['user_id'] != current_user['user_id']:
        return jsonify({'error': 'Medication not found'}), 404

    # Update status log
    log = json.loads(med.get('status_log') or '{}')
    log[time_slot] = status
    
    updates = {'status_log': json.dumps(log)}
    
    # If taken, decrement remaining doses
    if status == 'taken' and med.get('remaining_doses'):
        try:
            rem = int(med['remaining_doses'])
            if rem > 0: updates['remaining_doses'] = str(rem - 1)
        except ValueError: pass

    updated_med = db.update(med_id, updates)
    return jsonify(updated_med)


@medications_bp.delete('/<med_id>')
@require_auth
def delete_medication(current_user, med_id):
    """DELETE /api/medications/<id> — remove a prescription."""
    db  = _get_db()
    med = db.find_one('med_id', med_id)
    
    if not med or med['user_id'] != current_user['user_id']:
        return jsonify({'error': 'Medication not found'}), 404
        
    db.delete(med_id)
    return jsonify({'success': True})
