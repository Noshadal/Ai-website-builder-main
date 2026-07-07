import { motion } from "framer-motion"
import { CheckCircle2, XCircle, Loader2 } from "lucide-react"
import { metaFor, STATUS_STYLES } from "../lib/agentMeta.js"
import ProgressBar from "./ProgressBar.jsx"

function StatusIcon({ status }) {
  if (status === "completed")
    return <CheckCircle2 className="h-5 w-5 text-emerald-400" />
  if (status === "failed") return <XCircle className="h-5 w-5 text-rose-400" />
  if (status === "running")
    return <Loader2 className="h-5 w-5 animate-spin text-sky-400" />
  return null
}

export default function AgentCard({ agent, index }) {
  const meta = metaFor(agent.key)
  const status = STATUS_STYLES[agent.status] || STATUS_STYLES.pending
  const Icon = meta.icon

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.06 }}
      className={`rounded-2xl border border-slate-200 bg-white p-5 shadow-sm ring-1 ring-transparent transition hover:shadow-md dark:border-slate-800 dark:bg-slate-900 ${
        agent.status === "running" ? `${meta.ring} ring-2` : ""
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className={`flex h-11 w-11 items-center justify-center rounded-xl ${meta.bg}`}>
          <Icon className={`h-6 w-6 ${meta.accent}`} />
        </div>
        <div className="flex items-center gap-2">
          <span className={`h-2 w-2 rounded-full ${status.dot}`} />
          <span className={`text-xs font-medium ${status.text}`}>{status.label}</span>
          <StatusIcon status={agent.status} />
        </div>
      </div>

      <h3 className="mt-4 text-sm font-semibold text-slate-900 dark:text-white">
        {agent.name}
      </h3>
      <p className="mt-1 text-xs leading-relaxed text-slate-500 dark:text-slate-400">
        {agent.description}
      </p>

      <div className="mt-4">
        <ProgressBar value={agent.progress} />
        <div className="mt-1.5 flex items-center justify-between text-[11px] text-slate-400">
          <span>{agent.progress}%</span>
          {agent.error ? (
            <span className="max-w-[70%] truncate text-rose-400" title={agent.error}>
              {agent.error}
            </span>
          ) : null}
        </div>
      </div>
    </motion.div>
  )
}
