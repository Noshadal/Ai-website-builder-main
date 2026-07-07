import axios from "axios"

// Requests go to /api and are proxied to FastAPI (see vite.config.js).
const api = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
})

export async function checkHealth() {
  const { data } = await api.get("/health")
  return data
}

export async function createProject(prompt) {
  const { data } = await api.post("/projects", { prompt })
  return data // { job_id, status }
}

export async function getProject(jobId) {
  const { data } = await api.get(`/projects/${jobId}`)
  return data // JobState
}

export async function listProjects() {
  const { data } = await api.get("/projects")
  return data // JobState[]
}

export function downloadUrl(jobId) {
  return `/api/projects/${jobId}/download`
}

export default api
