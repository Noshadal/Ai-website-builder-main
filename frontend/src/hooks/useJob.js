import { useCallback, useEffect, useRef, useState } from "react"
import { getProject } from "../api/client.js"

const TERMINAL = new Set(["completed", "failed"])

/**
 * Polls a job's status every `interval` ms until it reaches a terminal state.
 * Returns the live JobState plus a manual refresh function.
 */
export function useJob(jobId, interval = 1500) {
  const [job, setJob] = useState(null)
  const [error, setError] = useState(null)
  const timer = useRef(null)

  const poll = useCallback(async () => {
    if (!jobId) return
    try {
      const data = await getProject(jobId)
      setJob(data)
      setError(null)
      if (TERMINAL.has(data.status) && timer.current) {
        clearInterval(timer.current)
        timer.current = null
      }
    } catch (err) {
      setError(err?.response?.data?.detail || err.message)
    }
  }, [jobId])

  useEffect(() => {
    setJob(null)
    if (!jobId) return
    poll()
    timer.current = setInterval(poll, interval)
    return () => {
      if (timer.current) clearInterval(timer.current)
      timer.current = null
    }
  }, [jobId, interval, poll])

  return { job, error, refresh: poll }
}
