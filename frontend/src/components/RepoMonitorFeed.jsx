import { useState } from 'react'

export default function RepoMonitorFeed() {
  const [owner, setOwner] = useState('nnitin09')
  const [repo, setRepo] = useState('dev-automation-agent')
  const [loading, setLoading] = useState(false)
  const [feed, setFeed] = useState(null)
  const [error, setError] = useState('')

  const handleMonitor = async (e) => {
    e.preventDefault()
    if (!owner.trim() || !repo.trim()) return

    setLoading(true)
    setError('')
    setFeed(null)

    try {
      const response = await fetch('/api/monitor', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ owner: owner.trim(), repo: repo.trim() }),
      })
      const data = await response.json()
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to monitor repository')
      }
      setFeed(data)
    } catch (err) {
      setError(err.message || 'An unexpected error occurred')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 shadow-lg">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-white">GitHub Repo Monitor</h2>
          <p className="text-sm text-slate-400">
            Fetch recent activity, issues, and pull requests for a repository.
          </p>
        </div>
        <span className="rounded-full bg-cyan-500/15 px-3 py-1 text-xs font-medium text-cyan-300">
          POST /api/monitor
        </span>
      </div>

      <form onSubmit={handleMonitor} className="space-y-4">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          <div>
            <label htmlFor="repo-owner" className="mb-1.5 block text-sm font-medium text-slate-300">
              Owner
            </label>
            <input
              id="repo-owner"
              type="text"
              required
              value={owner}
              onChange={(e) => setOwner(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2 text-sm text-slate-100 placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
            />
          </div>
          <div>
            <label htmlFor="repo-name" className="mb-1.5 block text-sm font-medium text-slate-300">
              Repository
            </label>
            <input
              id="repo-name"
              type="text"
              required
              value={repo}
              onChange={(e) => setRepo(e.target.value)}
              className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3.5 py-2 text-sm text-slate-100 placeholder-slate-500 focus:border-cyan-500 focus:outline-none"
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center justify-center rounded-lg bg-cyan-600 px-4 py-2 text-sm font-medium text-white transition hover:bg-cyan-500 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? 'Scanning Repo...' : 'Monitor Repository'}
        </button>
      </form>

      {error && (
        <div className="mt-4 rounded-lg border border-rose-500/30 bg-rose-500/10 p-3 text-sm text-rose-300">
          {error}
        </div>
      )}

      {feed && (
        <div className="mt-4 rounded-lg border border-slate-700 bg-slate-950 p-3">
          <p className="mb-1.5 text-xs font-medium uppercase tracking-wider text-cyan-400">
            Repository Snapshot
          </p>
          <pre className="max-h-80 overflow-auto text-xs text-slate-300">
            {JSON.stringify(feed, null, 2)}
          </pre>
        </div>
      )}
    </section>
  )
}
