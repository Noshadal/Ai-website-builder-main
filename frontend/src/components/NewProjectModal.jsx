import { useState } from "react"
import { motion, AnimatePresence } from "framer-motion"
import { Sparkles, X, Loader2 } from "lucide-react"

const EXAMPLES = [
  "Build a modern Solar Energy company website.",
  "Create a sleek SaaS landing page for an AI note-taking app.",
  "Design a website for an artisan coffee roastery.",
  "Build a portfolio site for a freelance product designer.",
]

export default function NewProjectModal({ open, onClose, onSubmit, submitting }) {
  const [prompt, setPrompt] = useState("")

  const submit = () => {
    const value = prompt.trim()
    if (value.length < 3 || submitting) return
    onSubmit(value)
  }

  const handleKeyDown = (e) => {
    if (e.nativeEvent.isComposing || e.keyCode === 229) return
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) submit()
  }

  return (
    <AnimatePresence>
      {open && (
        <motion.div
          className="fixed inset-0 z-50 flex items-center justify-center p-4"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
        >
          <div
            className="absolute inset-0 bg-slate-900/60 backdrop-blur-sm"
            onClick={submitting ? undefined : onClose}
          />
          <motion.div
            initial={{ scale: 0.95, y: 10, opacity: 0 }}
            animate={{ scale: 1, y: 0, opacity: 1 }}
            exit={{ scale: 0.95, opacity: 0 }}
            className="relative w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-xl dark:border-slate-800 dark:bg-slate-900"
          >
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-2">
                <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-sky-500/10">
                  <Sparkles className="h-5 w-5 text-sky-400" />
                </div>
                <div>
                  <h2 className="text-base font-bold text-slate-900 dark:text-white">
                    New Website Project
                  </h2>
                  <p className="text-xs text-slate-400">
                    Describe your website. The agents handle the rest.
                  </p>
                </div>
              </div>
              <button
                onClick={onClose}
                disabled={submitting}
                className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 disabled:opacity-40 dark:hover:bg-slate-800"
                aria-label="Close"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              onKeyDown={handleKeyDown}
              rows={4}
              autoFocus
              placeholder="e.g. Build a modern Solar Energy company website."
              className="mt-5 w-full resize-none rounded-xl border border-slate-200 bg-slate-50 p-3 text-sm text-slate-900 outline-none ring-sky-500 transition placeholder:text-slate-400 focus:ring-2 dark:border-slate-700 dark:bg-slate-800 dark:text-white"
            />

            <div className="mt-3 flex flex-wrap gap-2">
              {EXAMPLES.map((ex) => (
                <button
                  key={ex}
                  onClick={() => setPrompt(ex)}
                  className="rounded-full border border-slate-200 px-3 py-1 text-[11px] text-slate-500 transition hover:border-sky-400 hover:text-sky-500 dark:border-slate-700 dark:text-slate-400"
                >
                  {ex}
                </button>
              ))}
            </div>

            <div className="mt-6 flex items-center justify-between">
              <span className="text-[11px] text-slate-400">
                Tip: press Cmd/Ctrl + Enter to launch
              </span>
              <button
                onClick={submit}
                disabled={submitting || prompt.trim().length < 3}
                className="flex items-center gap-2 rounded-xl bg-sky-500 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-sky-600 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {submitting ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Starting...
                  </>
                ) : (
                  <>
                    <Sparkles className="h-4 w-4" />
                    Generate Website
                  </>
                )}
              </button>
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
