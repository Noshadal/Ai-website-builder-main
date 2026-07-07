import { useEffect, useRef, useState } from "react"
import { Terminal, AlertTriangle } from "lucide-react"

export default function LogsPanel({ logs = [] }) {
  const [tab, setTab] = useState("all")
  const bottomRef = useRef(null)

  const filtered =
    tab === "errors" ? logs.filter((l) => l.level === "error") : logs

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" })
  }, [filtered.length])

  return (
    <div className="flex h-full flex-col rounded-2xl border border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900">
      <div className="flex items-center justify-between border-b border-slate-200 px-4 py-3 dark:border-slate-800">
        <div className="flex items-center gap-2 text-sm font-semibold text-slate-900 dark:text-white">
          <Terminal className="h-4 w-4 text-sky-400" />
          Activity Logs
        </div>
        <div className="flex gap-1 rounded-lg bg-slate-100 p-0.5 text-xs dark:bg-slate-800">
          {["all", "errors"].map((t) => (
            <button
              key={t}
              onClick={() => setTab(t)}
              className={`rounded-md px-2.5 py-1 font-medium capitalize transition ${
                tab === t
                  ? "bg-white text-slate-900 shadow-sm dark:bg-slate-700 dark:text-white"
                  : "text-slate-500 hover:text-slate-700 dark:hover:text-slate-300"
              }`}
            >
              {t}
            </button>
          ))}
        </div>
      </div>

      <div className="flex-1 space-y-1.5 overflow-y-auto p-4 font-mono text-xs">
        {filtered.length === 0 ? (
          <p className="text-slate-400">No logs yet.</p>
        ) : (
          filtered.map((log, i) => (
            <div key={i} className="flex gap-2 leading-relaxed">
              <span className="shrink-0 text-slate-400">
                {new Date(log.timestamp).toLocaleTimeString()}
              </span>
              <span
                className={`shrink-0 font-semibold ${
                  log.level === "error" ? "text-rose-400" : "text-sky-400"
                }`}
              >
                [{log.agent}]
              </span>
              <span
                className={
                  log.level === "error"
                    ? "text-rose-300"
                    : "text-slate-600 dark:text-slate-300"
                }
              >
                {log.level === "error" && (
                  <AlertTriangle className="mr-1 inline h-3 w-3" />
                )}
                {log.message}
              </span>
            </div>
          ))
        )}
        <div ref={bottomRef} />
      </div>
    </div>
  )
}
