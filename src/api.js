const DEFAULT_API_BASE = 'http://localhost:8000';

export function getApiBase() {
  return localStorage.getItem('apiBase') || DEFAULT_API_BASE;
}

export function setApiBase(url) {
  localStorage.setItem('apiBase', url.replace(/\/$/, ''));
}

export function getToken() {
  return localStorage.getItem('token');
}

function authHeaders() {
  const token = getToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function handle(resp) {
  if (!resp.ok) {
    let detail = resp.statusText;
    try {
      const body = await resp.json();
      detail = body.detail || detail;
    } catch (_) {}
    throw new Error(detail);
  }
  return resp.json();
}

export async function login(email, password) {
  const resp = await fetch(`${getApiBase()}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password }),
  });
  const data = await handle(resp);
  localStorage.setItem('token', data.access_token);
  localStorage.setItem('fullName', data.full_name);
  return data;
}

export async function register(email, fullName, password) {
  const resp = await fetch(`${getApiBase()}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, full_name: fullName, password }),
  });
  const data = await handle(resp);
  localStorage.setItem('token', data.access_token);
  localStorage.setItem('fullName', data.full_name);
  return data;
}

export function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('fullName');
}

export async function runCheck(payload) {
  const resp = await fetch(`${getApiBase()}/checks/run`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...authHeaders() },
    body: JSON.stringify(payload),
  });
  return handle(resp);
}

export async function listChecks() {
  const resp = await fetch(`${getApiBase()}/checks`, { headers: authHeaders() });
  return handle(resp);
}

export async function getCheck(id) {
  const resp = await fetch(`${getApiBase()}/checks/${id}`, { headers: authHeaders() });
  return handle(resp);
}

export function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const r = new FileReader();
    r.onload = () => resolve(r.result.split(',')[1]);
    r.onerror = () => reject(new Error('Could not read file'));
    r.readAsDataURL(file);
  });
}
