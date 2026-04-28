/**
 * MediCare Pro — app.js
 * Global JavaScript: API helpers, auth, routing, shared UI utilities
 * ============================================================
 * HOW TO ADD A NEW FEATURE:
 *   1. Add your page HTML file to /frontend/
 *   2. Register any API endpoints in your Python feature file
 *   3. Add a route entry to ROUTES below
 *   4. Add a nav item in the sidebar (index.html / dashboard.html)
 *   5. Call your API with api.get() / api.post() etc.
 * ============================================================
 */

'use strict';

/* ============================================================
   CONFIG
   ============================================================ */
const CONFIG = {
  API_BASE: '/api',
  APP_NAME: 'MediCare Pro',
};

/* ============================================================
   ROUTES
   Add new pages here as you build them.
   ============================================================ */
const ROUTES = {
  login:     'index.html',
  dashboard: 'dashboard.html',
  doctor_dashboard: 'doctor_dashboard.html',
  vitals:    'vitals.html',
  medications: 'medications.html',
};

/* ============================================================
   API HELPER
   Wraps fetch with auth headers, JSON handling & error parsing.
   ============================================================ */
const api = {
  /** Build a full URL from a relative path */
  url(path) {
    return `${CONFIG.API_BASE}${path}`;
  },

  /** Get the stored auth token */
  token() {
    return sessionStorage.getItem('auth_token');
  },

  /** Base fetch wrapper */
  async request(method, path, body = null) {
    const headers = { 'Content-Type': 'application/json' };
    const token = this.token();
    if (token) headers['Authorization'] = `Bearer ${token}`;

    const options = { method, headers };
    if (body) options.body = JSON.stringify(body);

    try {
      const response = await fetch(this.url(path), options);

      // Handle auth expiry
      if (response.status === 401) {
        auth.logout();
        return { ok: false, error: 'Session expired. Please log in again.' };
      }

      const data = await response.json();
      return { ok: response.ok, status: response.status, data };
    } catch (err) {
      console.error(`API ${method} ${path} failed:`, err);
      return { ok: false, error: 'Network error. Please check your connection.' };
    }
  },

  get(path)         { return this.request('GET',    path); },
  post(path, body)  { return this.request('POST',   path, body); },
  put(path, body)   { return this.request('PUT',    path, body); },
  delete(path)      { return this.request('DELETE', path); },
};

/* ============================================================
   AUTH
   Login, logout, session storage, role checks
   ============================================================ */
const auth = {
  /** Store user session after successful login */
  setSession(token, user) {
    sessionStorage.setItem('auth_token', token);
    sessionStorage.setItem('auth_user',  JSON.stringify(user));
  },

  /** Get current logged-in user object */
  getUser() {
    const raw = sessionStorage.getItem('auth_user');
    return raw ? JSON.parse(raw) : null;
  },

  /** Check if user is logged in */
  isLoggedIn() {
    return !!this.token();
  },

  token() {
    return sessionStorage.getItem('auth_token');
  },

  /** Get user role: 'patient' | 'doctor' | null */
  getRole() {
    const user = this.getUser();
    return user ? user.role : null;
  },

  /** Clear session and redirect to login */
  logout() {
    sessionStorage.removeItem('auth_token');
    sessionStorage.removeItem('auth_user');
    router.go('login');
  },

  /** Protect a page — redirect to login if not authenticated */
  requireAuth() {
    if (!this.isLoggedIn()) {
      router.go('login');
      return false;
    }
    return true;
  },

  /** Restrict a page to a specific role */
  requireRole(role) {
    if (!this.requireAuth()) return false;
    if (this.getRole() !== role) {
      router.go('dashboard');
      return false;
    }
    return true;
  },
};

/* ============================================================
   ROUTER
   Simple page navigation helper
   ============================================================ */
const router = {
  /** Navigate to a named route */
  go(routeName, params = {}) {
    const page = ROUTES[routeName];
    if (!page) {
      console.warn(`Unknown route: ${routeName}`);
      return;
    }
    const query = new URLSearchParams(params).toString();
    window.location.href = query ? `${page}?${query}` : page;
  },

  /** Get URL query param by name */
  getParam(name) {
    return new URLSearchParams(window.location.search).get(name);
  },
};

/* ============================================================
   UI UTILITIES
   Reusable UI helpers: toasts, loaders, modals, form errors
   ============================================================ */
const ui = {
  /* --- Toast Notifications --- */
  _toastContainer: null,

  _getToastContainer() {
    if (!this._toastContainer) {
      this._toastContainer = document.createElement('div');
      this._toastContainer.id = 'toast-container';
      Object.assign(this._toastContainer.style, {
        position: 'fixed',
        bottom:   '24px',
        right:    '24px',
        zIndex:   '9999',
        display:  'flex',
        flexDirection: 'column',
        gap:      '8px',
      });
      document.body.appendChild(this._toastContainer);
    }
    return this._toastContainer;
  },

  /**
   * Show a toast notification
   * @param {string} message
   * @param {'success'|'error'|'warning'|'info'} type
   * @param {number} duration ms (default 4000)
   */
  toast(message, type = 'info', duration = 4000) {
    const colors = {
      success: { bg: 'rgba(0,106,97,0.95)',  text: '#fff' },
      error:   { bg: 'rgba(186,26,26,0.95)', text: '#fff' },
      warning: { bg: 'rgba(217,119,6,0.95)', text: '#fff' },
      info:    { bg: 'rgba(0,91,176,0.95)',  text: '#fff' },
    };

    const icons = { success: 'check_circle', error: 'error', warning: 'warning', info: 'info' };
    const { bg, text } = colors[type] || colors.info;

    const toast = document.createElement('div');
    Object.assign(toast.style, {
      display:      'flex',
      alignItems:   'center',
      gap:          '8px',
      padding:      '12px 16px',
      borderRadius: '12px',
      background:   bg,
      color:        text,
      fontSize:     '14px',
      fontFamily:   'Inter, sans-serif',
      fontWeight:   '500',
      boxShadow:    '0 4px 20px rgba(0,0,0,0.15)',
      minWidth:     '260px',
      maxWidth:     '380px',
      opacity:      '0',
      transform:    'translateY(8px)',
      transition:   'opacity 0.2s, transform 0.2s',
    });

    toast.innerHTML = `
      <span class="material-symbols-outlined" style="font-size:18px">${icons[type]}</span>
      <span>${message}</span>
    `;

    this._getToastContainer().appendChild(toast);
    requestAnimationFrame(() => {
      toast.style.opacity = '1';
      toast.style.transform = 'translateY(0)';
    });

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateY(8px)';
      setTimeout(() => toast.remove(), 200);
    }, duration);
  },

  /* --- Loading Spinner on a Button --- */
  /**
   * Set a button into loading state
   * @param {HTMLButtonElement} btn
   * @param {boolean} loading
   * @param {string} loadingText optional replacement text
   */
  setButtonLoading(btn, loading, loadingText = 'Loading...') {
    if (loading) {
      btn.dataset.originalText = btn.innerHTML;
      btn.innerHTML = `
        <svg width="16" height="16" viewBox="0 0 16 16" fill="none" style="animation:spin 0.8s linear infinite">
          <circle cx="8" cy="8" r="6" stroke="currentColor" stroke-width="2" stroke-dasharray="28" stroke-dashoffset="10" stroke-linecap="round"/>
        </svg>
        ${loadingText}
      `;
      btn.disabled = true;
      if (!document.getElementById('spin-keyframes')) {
        const style = document.createElement('style');
        style.id = 'spin-keyframes';
        style.textContent = '@keyframes spin { to { transform: rotate(360deg); } }';
        document.head.appendChild(style);
      }
    } else {
      btn.innerHTML = btn.dataset.originalText || btn.innerHTML;
      btn.disabled = false;
    }
  },

  /* --- Form Validation Error Display --- */
  /**
   * Show error message below a form field
   * @param {string} fieldId
   * @param {string} message
   */
  showFieldError(fieldId, message) {
    const field = document.getElementById(fieldId);
    if (!field) return;

    field.classList.add('form-input--error');

    const existing = field.parentElement.querySelector('.form-error');
    if (existing) existing.remove();

    const errEl = document.createElement('span');
    errEl.className = 'form-error';
    errEl.textContent = message;
    field.parentElement.appendChild(errEl);
  },

  /**
   * Clear all validation errors in a form
   * @param {HTMLFormElement|string} formOrId
   */
  clearFormErrors(formOrId) {
    const form = typeof formOrId === 'string'
      ? document.getElementById(formOrId)
      : formOrId;
    if (!form) return;
    form.querySelectorAll('.form-error').forEach(el => el.remove());
    form.querySelectorAll('.form-input--error').forEach(el => {
      el.classList.remove('form-input--error');
    });
  },

  /* --- Modal --- */
  openModal(modalId)  {
    const overlay = document.getElementById(modalId);
    if (overlay) overlay.classList.add('is-open');
  },

  closeModal(modalId) {
    const overlay = document.getElementById(modalId);
    if (overlay) overlay.classList.remove('is-open');
  },

  /* --- Sidebar toggle (mobile) --- */
  toggleSidebar() {
    const sidebar = document.querySelector('.sidebar');
    if (sidebar) sidebar.classList.toggle('is-open');
  },

  /* --- Format a date string nicely --- */
  formatDate(isoString) {
    const d = new Date(isoString);
    return d.toLocaleDateString('en-US', { year: 'numeric', month: 'short', day: 'numeric' });
  },

  /* --- Format a number with units --- */
  formatVital(value, unit) {
    return `${value} ${unit}`;
  },
};

/* ============================================================
   COMPONENTS
   Reusable HTML generators for common UI patterns
   ============================================================ */
const components = {
  /**
   * Generate a status chip HTML string
   * @param {string} label
   * @param {'healthy'|'warning'|'critical'|'neutral'} state
   */
  chip(label, state = 'neutral') {
    return `<span class="chip chip--${state}">${label}</span>`;
  },

  /**
   * Generate a status dot + label
   * @param {string} label
   * @param {'active'|'warning'|'critical'|'inactive'} state
   */
  statusIndicator(label, state = 'active') {
    return `
      <span class="status-indicator">
        <span class="status-dot status-dot--${state}"></span>
        ${label}
      </span>
    `;
  },

  /**
   * Generate a skeleton loader block
   * @param {string} width e.g. '100%'
   * @param {string} height e.g. '24px'
   */
  skeleton(width = '100%', height = '20px') {
    return `<div class="skeleton" style="width:${width};height:${height}"></div>`;
  },
};

/* ============================================================
   SIDEBAR ACTIVE STATE
   Automatically highlights the current page in the nav
   ============================================================ */
function highlightActiveNav() {
  const currentPage = window.location.pathname.split('/').pop();
  document.querySelectorAll('.nav-item').forEach(item => {
    const href = item.getAttribute('href') || '';
    if (href.includes(currentPage)) {
      item.classList.add('nav-item--active');
    }
  });
}

/* ============================================================
   ALARM SYSTEM
   Monitors medication schedules and triggers alerts
   ============================================================ */
const alarm = {
  _interval: null,
  _audio: new Audio('https://assets.mixkit.co/active_storage/sfx/2869/2869-preview.mp3'),
  
  init() {
    if (this._interval) return;
    this._checkMeds();
    this._interval = setInterval(() => this._checkMeds(), 60000);
    console.log("Alarm system active");
  },

  async _checkMeds() {
    if (!auth.isLoggedIn()) return;
    const res = await api.get('/medications');
    if (!res.ok) return;

    const now = new Date();
    const currentTime = now.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
    const todayStr = now.toISOString().split('T')[0];

    res.data.medications.forEach(med => {
      const schedules = med.schedule_times || [];
      const statusLog = med.status_log || {};

      schedules.forEach(time => {
        const timeSlot = `${todayStr}T${time}`;
        if (time === currentTime && !statusLog[timeSlot]) {
          this._trigger(med, time, timeSlot);
        }
      });
    });
  },

  _trigger(med, time, timeSlot) {
    this._audio.loop = true;
    this._audio.play().catch(() => {});

    let modal = document.getElementById('alarm-modal');
    if (!modal) {
      modal = document.createElement('div');
      modal.id = 'alarm-modal';
      modal.className = 'modal-overlay';
      document.body.appendChild(modal);
    }

    modal.innerHTML = `
      <div class="modal" style="border: 2px solid var(--color-primary); text-align: center;">
        <div class="status-indicator" style="margin-bottom: 12px; justify-content: center;">
          <span class="status-dot status-dot--active"></span>
          <span class="text-label-md" style="color: var(--color-primary)">ALARM ACTIVE</span>
        </div>
        <h2 class="text-headline-md">Time for ${med.name}</h2>
        <p class="text-body-md">Scheduled: ${time}</p>
        <p class="text-label-sm" style="color: var(--color-error); margin-bottom: 24px;">Critical: Failure to take will alert emergency contact.</p>
        <div class="grid grid--2">
          <button class="btn btn--secondary" onclick="alarm.dismiss()">Snooze</button>
          <button class="btn btn--primary" onclick="alarm.take('${med.med_id}', '${timeSlot}')">Take Now</button>
        </div>
        <button class="btn btn--sm" style="margin-top: 16px; color: var(--color-error);" onclick="alarm.alertFamily('${med.name}')">
          Notify Emergency Contact Now
        </button>
      </div>
    `;
    modal.classList.add('is-open');

    // Auto-alert family if missed for 30 mins (simulated)
    setTimeout(() => {
      const currentModal = document.getElementById('alarm-modal');
      if (currentModal && currentModal.classList.contains('is-open')) {
        this.alertFamily(med.name);
      }
    }, 1800000); // 30 mins
  },

  alertFamily(medName) {
    const user = auth.getUser();
    if (!user || !user.emergency_name) return;

    ui.toast(`Emergency Alert sent to ${user.emergency_name} (${user.emergency_phone})`, 'error', 8000);
    console.log(`EMERGENCY: ${user.name} missed ${medName}. Notifying ${user.emergency_name}...`);
    
    // In a real app, this would call a backend service like Twilio
  },

  dismiss() {
    this._audio.pause();
    this._audio.currentTime = 0;
    document.getElementById('alarm-modal').classList.remove('is-open');
  },

  async take(id, slot) {
    const res = await api.request('PATCH', `/medications/${id}/status`, { time_slot: slot, status: 'taken' });
    if (res.ok) {
      ui.toast('Medication recorded', 'success');
      this.dismiss();
      if (window.location.pathname.includes('medications.html')) window.location.reload();
    }
  }
};

/* ============================================================
   INIT
   ============================================================ */
document.addEventListener('DOMContentLoaded', () => {
  highlightActiveNav();
  alarm.init(); // Start monitoring schedules

  // Close sidebar when clicking outside (mobile)
  document.addEventListener('click', (e) => {
    const sidebar = document.querySelector('.sidebar');
    const toggle = document.querySelector('[data-sidebar-toggle]');
    if (sidebar && sidebar.classList.contains('is-open')) {
      if (!sidebar.contains(e.target) && !toggle?.contains(e.target)) {
        sidebar.classList.remove('is-open');
      }
    }
  });

  // Close modals on overlay click
  document.querySelectorAll('.modal-overlay').forEach(overlay => {
    overlay.addEventListener('click', (e) => {
      if (e.target === overlay) {
        overlay.classList.remove('is-open');
      }
    });
  });
});
