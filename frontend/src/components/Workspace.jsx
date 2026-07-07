import { Download, Sparkles, Rocket, FolderCheck } from "lucide-react"
import AgentCard from "./AgentCard.jsx"
import LogsPanel from "./LogsPanel.jsx"
import ProgressBar from "./ProgressBar.jsx"
import { downloadUrl } from "../api/client.js"

function EmptyState({ onNew }) {
  return (
    <div className="flex h-full flex-col items-center justify-center px-6 text-center">
      <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-sky-500/10">
        <Rocket className="h-8 w-8 text-sky-400" />
      </div>
      <h2 className="mt-6 text-xl font-bold text-slate-900 dark:text-white text-balance">
        Turn one prompt into a full website plan
      </h2>
      <p className="mt-2 max-w-md text-sm leading-relaxed text-slate-500 dark:text-slate-400 text-pretty">
        Five AI agents collaborate to write your content, craft image prompts,
        research design inspiration, and package everything for download.
      </p>
      <button
        onClick={onNew}
        className="mt-6 flex items-center gap-2 rounded-xl bg-sky-500 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-sky-600"
      >
        <Sparkles className="h-4 w-4" />
        Start a New Project
      </button>
    </div>
  )
}

export default function Workspace({ job, error, onNew }) {
  if (!job) return <EmptyState onNew={onNew} />

  const isDone = job.status === "completed"
  const isFailed = job.status === "failed"

  return (
    <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      {/* Header */}
      <div className="flex flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900 sm:flex-row sm:items-center sm:justify-between">
        <div className="min-w-0">
          <p className="text-xs font-semibold uppercase tracking-wide text-sky-400">
            {job.result_summary?.site_name ? "Project" : "Prompt"}
          </p>
          <h1 className="mt-1 truncate text-lg font-bold text-slate-900 dark:text-white">
            {job.result_summary?.site_name || job.prompt}
          </h1>
          <p className="mt-0.5 truncate text-xs text-slate-400">{job.prompt}</p>
        </div>
        <div className="flex shrink-0 items-center gap-3">
          <div className="text-right">
            <p className="text-2xl font-bold text-slate-900 dark:text-white">
              {job.progress}%
            </p>
            <p className="text-[11px] capitalize text-slate-400">{job.status}</p>
          </div>
          <a
            href={isDone && job.download_ready ? downloadUrl(job.job_id) : undefined}
            onClick={(e) => {
              if (!(isDone && job.download_ready)) e.preventDefault()
            }}
            className={`flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition ${
              isDone && job.download_ready
                ? "bg-emerald-500 text-white hover:bg-emerald-600"
                : "cursor-not-allowed bg-slate-200 text-slate-400 dark:bg-slate-800"
            }`}
          >
            <Download className="h-4 w-4" />
            Download
          </a>
        </div>
      </div>

      <div className="mt-3">
        <ProgressBar value={job.progress} />
      </div>

      {error && (
        <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-600 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300">
          {error}
        </div>
      )}

      {isFailed && job.error && (
        <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-600 dark:border-rose-500/30 dark:bg-rose-500/10 dark:text-rose-300">
          Pipeline failed: {job.error}
        </div>
      )}

      {isDone && job.result_summary?.files?.length > 0 && (
        <div className="mt-4 rounded-2xl border border-emerald-200 bg-emerald-50 p-4 dark:border-emerald-500/30 dark:bg-emerald-500/10">
          <div className="flex items-center gap-2 text-sm font-semibold text-emerald-700 dark:text-emerald-300">
            <FolderCheck className="h-4 w-4" />
            Project package ready: {job.result_summary.project_name}
          </div>
          <ul className="mt-2 flex flex-wrap gap-2">
            {job.result_summary.files.map((f) => (
              <li
                key={f}
                className="rounded-md bg-white px-2 py-1 font-mono text-[11px] text-emerald-700 dark:bg-slate-900 dark:text-emerald-300"
              >
                {f}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Agent grid */}
      <h2 className="mt-8 text-sm font-semibold uppercase tracking-wide text-slate-400">
        Agents
      </h2>
      <div className="mt-3 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {job.agents.map((agent, i) => (
          <AgentCard key={agent.key} agent={agent} index={i} />
        ))}
      </div>

      {/* Logs */}
      <h2 className="mt-8 text-sm font-semibold uppercase tracking-wide text-slate-400">
        Live Activity
      </h2>
      <div className="mt-3 h-80">
        <LogsPanel logs={job.logs} />
      </div>
    </div>
  )
}
