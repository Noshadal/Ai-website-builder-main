import { Brain, FileText, ImageIcon, Palette, FolderTree, Bot } from "lucide-react"

// Visual metadata for each agent key. Unknown keys fall back to a generic bot,
// so brand-new agents added on the backend still render nicely.
export const AGENT_META = {
  manager: { icon: Brain, accent: "text-sky-400", ring: "ring-sky-500/30", bg: "bg-sky-500/10" },
  content: { icon: FileText, accent: "text-emerald-400", ring: "ring-emerald-500/30", bg: "bg-emerald-500/10" },
  image_prompt: { icon: ImageIcon, accent: "text-amber-400", ring: "ring-amber-500/30", bg: "bg-amber-500/10" },
  design_research: { icon: Palette, accent: "text-rose-400", ring: "ring-rose-500/30", bg: "bg-rose-500/10" },
  organizer: { icon: FolderTree, accent: "text-indigo-400", ring: "ring-indigo-500/30", bg: "bg-indigo-500/10" },
}

export function metaFor(key) {
  return (
    AGENT_META[key] || {
      icon: Bot,
      accent: "text-slate-400",
      ring: "ring-slate-500/30",
      bg: "bg-slate-500/10",
    }
  )
}

export const STATUS_STYLES = {
  pending: { label: "Pending", dot: "bg-slate-400", text: "text-slate-400" },
  running: { label: "Running", dot: "bg-sky-400 animate-pulse", text: "text-sky-400" },
  completed: { label: "Completed", dot: "bg-emerald-400", text: "text-emerald-400" },
  failed: { label: "Failed", dot: "bg-rose-500", text: "text-rose-400" },
}
