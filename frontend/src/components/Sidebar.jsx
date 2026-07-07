import { Plus, Sparkles, Moon, Sun, History, X } from "lucide-react"
import { useTheme } from "../context/ThemeContext.jsx"
import { STATUS_STYLES } from "../lib/agentMeta.js"

export default function Sidebar({
  projects = [],
  activeId,
  onSelect,
  onNew,
  open,
  onClose,
}) {
  const { theme, toggle } = useTheme()

  return (
    <>
      {/* Mobile overlay */}
      {open && (
        <div
          className="fixed inset-0 z-30 bg-slate-900/60 backdrop-blur-sm lg:hidden"
          onClick={onClose}
          aria-hidden
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-slate-200 bg-white transition-transform dark:border-slate-800 dark:bg-slate-900 lg:static lg:translate-x-0 ${
          open ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex items-center justify-between px-5 py-5">
          <div className="flex items-center gap-2">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-sky-500/10">
              <Sparkles className="h-5 w-5 text-sky-400" />
            </div>
            <div>
              <p className="text-sm font-bold leading-tight text-slate-900 dark:text-white">
                AI Builder
              </p>
              <p className="text-[11px] text-slate-400">Multi-Agent Studio</p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 lg:hidden"
            aria-label="Close sidebar"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="px-4">
          <button
            onClick={onNew}
            className="flex w-full items-center justify-center gap-2 rounded-xl bg-sky-500 px-4 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-sky-600 focus:outline-none focus:ring-2 focus:ring-sky-500 focus:ring-offset-2 focus:ring-offset-white dark:focus:ring-offset-slate-900"
          >
            <Plus className="h-4 w-4" />
            New Project
          </button>
        </div>

        <div className="mt-6 flex items-center gap-2 px-5 text-xs font-semibold uppercase tracking-wide text-slate-400">
          <History className="h-3.5 w-3.5" />
          Project History
        </div>

        <nav className="mt-2 flex-1 space-y-1 overflow-y-auto px-3 pb-4">
          {projects.length === 0 ? (
            <p className="px-2 py-4 text-xs text-slate-400">
              No projects yet. Start by creating one.
            </p>
          ) : (
            projects.map((p) => {
              const status = STATUS_STYLES[p.status] || STATUS_STYLES.pending
              return (
                <button
                  key={p.job_id}
                  onClick={() => onSelect(p.job_id)}
                  className={`flex w-full flex-col items-start gap-1 rounded-xl px-3 py-2.5 text-left transition ${
                    activeId === p.job_id
                      ? "bg-sky-50 dark:bg-sky-500/10"
                      : "hover:bg-slate-100 dark:hover:bg-slate-800"
                  }`}
                >
                  <div className="flex w-full items-center gap-2">
                    <span className={`h-2 w-2 shrink-0 rounded-full ${status.dot}`} />
                    <span className="truncate text-sm font-medium text-slate-800 dark:text-slate-100">
                      {p.result_summary?.site_name || p.prompt}
                    </span>
                  </div>
                  <span className="pl-4 text-[11px] text-slate-400">
                    {new Date(p.created_at).toLocaleString()}
                  </span>
                </button>
              )
            })
          )}
        </nav>

        <div className="border-t border-slate-200 p-4 dark:border-slate-800">
          <button
            onClick={toggle}
            className="flex w-full items-center justify-between rounded-xl px-3 py-2.5 text-sm font-medium text-slate-600 transition hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
          >
            <span className="flex items-center gap-2">
              {theme === "dark" ? (
                <Moon className="h-4 w-4" />
              ) : (
                <Sun className="h-4 w-4" />
              )}
              {theme === "dark" ? "Dark Mode" : "Light Mode"}
            </span>
            <span className="text-xs text-slate-400">Toggle</span>
          </button>
        </div>
      </aside>
    </>
  )
}
