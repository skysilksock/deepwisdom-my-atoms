const BASE = '/api'

function headers() {
  const h = { 'Content-Type': 'application/json' }
  const uid = localStorage.getItem('atoms_user_id')
  if (uid) h['X-User-Id'] = uid
  return h
}

export async function login(username) {
  const res = await fetch(`${BASE}/users/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username }),
  })
  if (!res.ok) throw new Error('Login failed')
  const data = await res.json()
  localStorage.setItem('atoms_user_id', data.id)
  localStorage.setItem('atoms_username', data.username)
  return data
}

export function getUserId() {
  return localStorage.getItem('atoms_user_id')
}

export function getUsername() {
  return localStorage.getItem('atoms_username')
}

export function logout() {
  localStorage.removeItem('atoms_user_id')
  localStorage.removeItem('atoms_username')
}

export async function getConversations() {
  const res = await fetch(`${BASE}/conversations`, { headers: headers() })
  return res.json()
}

export async function createConversation(title = '') {
  const res = await fetch(`${BASE}/conversations`, {
    method: 'POST',
    headers: headers(),
    body: JSON.stringify({ title }),
  })
  return res.json()
}

export async function updateConversation(id, title) {
  const res = await fetch(`${BASE}/conversations/${id}`, {
    method: 'PUT',
    headers: headers(),
    body: JSON.stringify({ title }),
  })
  return res.json()
}

export async function deleteConversation(id) {
  await fetch(`${BASE}/conversations/${id}`, {
    method: 'DELETE',
    headers: headers(),
  })
}

export async function getMessages(convId) {
  const res = await fetch(`${BASE}/conversations/${convId}/messages`, { headers: headers() })
  return res.json()
}

export function chatSSE(convId, message) {
  const url = `${BASE}/conversations/${convId}/chat`
  return fetch(url, {
    method: 'POST',
    headers: headers(),
    body: JSON.stringify({ message }),
  })
}

export async function getConversationProject(convId) {
  const res = await fetch(`${BASE}/projects/conversation/${convId}`, { headers: headers() })
  if (!res.ok) return null
  return res.json()
}

export async function getProject(projectId) {
  const res = await fetch(`${BASE}/projects/${projectId}`, { headers: headers() })
  return res.json()
}

export async function updateProject(projectId, htmlContent) {
  const res = await fetch(`${BASE}/projects/${projectId}`, {
    method: 'PUT',
    headers: headers(),
    body: JSON.stringify({ html_content: htmlContent }),
  })
  return res.json()
}

export function getPreviewUrl(projectId) {
  return `${BASE}/projects/${projectId}/preview`
}

export async function getSkills() {
  const res = await fetch(`${BASE}/skills`)
  const data = await res.json()
  return data.skills || []
}

export async function getActiveSkill(convId) {
  const res = await fetch(`${BASE}/conversations/${convId}/active-skill`, { headers: headers() })
  const data = await res.json()
  return data.skill || ''
}