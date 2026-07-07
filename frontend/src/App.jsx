import { useCallback, useEffect, useState } from "react"
import { Menu, AlertTriangle } from "lucide-react"
import Sidebar from "./components/Sidebar.jsx"
import Workspace from "./components/Workspace.jsx"
import NewProjectModal from "./components/NewProjectModal.jsx"
import { useJob } from "./hooks/useJob.js"
import { checkHealth, createProject, listProjects } from "./api/client.js"

export default function App() {
  const [projects, setProjects] = useState([])
  const [activeId, setActiveId] = useState(null)
  const [modalOpen, setModalOpen] = useState(false)
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [health, setHealth] = useState(null)
  const [banner, setBanner] = useState(null)

  const { job, error } = useJob(activeId)

  const refreshProjects = useCallback(async () => {
    try {
      setProjects(await listProjects())
    } catch {
      /* backend may not be running yet */
    }
  }, [])

  useEffect(() => {
    checkHealth()
      .then(setHealth)
      .catch(() =>
        setBanner("Cannot reach the backend. Start it with: uvicorn main:app --reload"),
      )
    refreshProjects()
  }, [refreshProjects])

  // Keep history fresh while a job runs.
  useEffect(() => {
    if (!activeId) return
    const t = setInterval(refreshProjects, 2000)
    return () => clearInterval(t)
  }, [activeId, refreshProjects])

  const handleNew = () => {
    setBanner(null)
    setModalOpen(true)
  }

  const handleSubmit = async (prompt) => {
    setSubmitting(true)
    setBanner(null)
    try {
      const { job_id } = await createProject(prompt)
      setModalOpen(false)
      setActiveId(job_id)
      setSidebarOpen(false)
      await refreshProjects()
    } catch (err) {
      setBanner(err?.response?.data?.detail || err.message)
    } finally {
      setSubmitting(false)
    }
  }

  const handleSelect = (id) => {
    setActiveId(id)
    setSidebarOpen(false)
  }

  return (
    <div className="flex h-screen overflow-hidden">
      <Sidebar
        projects={projects}
        activeId={activeId}
        onSelect={handleSelect}
        onNew={handleNew}
        open={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Mobile top bar */}
        <header className="flex items-center gap-3 border-b border-slate-200 px-4 py-3 dark:border-slate-800 lg:hidden">
          <button
            onClick={() => setSidebarOpen(true)}
            className="rounded-lg p-2 text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
            aria-label="Open sidebar"
          >
            <Menu className="h-5 w-5" />
          </button>
          <span className="text-sm font-bold text-slate-900 dark:text-white">
            AI Website Builder
          </span>
        </header>

        {(banner ||
          (health && !health.groq_configured)) && (
          <div className="flex items-center gap-2 border-b border-amber-200 bg-amber-50 px-4 py-2.5 text-xs text-amber-700 dark:border-amber-500/30 dark:bg-amber-500/10 dark:text-amber-300">
            <AlertTriangle className="h-4 w-4 shrink-0" />
            {banner ||
              "GROQ_API_KEY is not configured on the backend. Add it to backend/.env and restart the server."}
          </div>
        )}

        <main className="flex-1 overflow-y-auto">
          <Workspace job={job} error={error} onNew={handleNew} />
        </main>
      </div>

      <NewProjectModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        onSubmit={handleSubmit}
        submitting={submitting}
      />
    </div>
  )
}
