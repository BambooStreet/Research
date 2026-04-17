import type { EvidenceItem } from '../types'

interface Props {
  evidence: EvidenceItem[]
}

function evidenceTypeColor(type: string): string {
  switch (type) {
    case 'supports':
      return 'text-green-400 bg-green-900/30'
    case 'contradicts':
      return 'text-red-400 bg-red-900/30'
    case 'extends':
      return 'text-blue-400 bg-blue-900/30'
    case 'baseline':
      return 'text-amber-400 bg-amber-900/30'
    default:
      return 'text-zinc-400 bg-zinc-800'
  }
}

export function EvidencePanel({ evidence }: Props) {
  if (evidence.length === 0) {
    return (
      <div className="p-4 text-zinc-500 text-sm">
        No evidence items yet. Evidence links will appear as the agent cites papers.
      </div>
    )
  }

  return (
    <div className="p-4">
      <h3 className="text-sm font-semibold text-zinc-300 mb-3">
        Evidence ({evidence.length})
      </h3>
      <div className="space-y-2">
        {evidence.map((item) => (
          <div
            key={item.id}
            className="p-2 bg-zinc-800 rounded border border-zinc-700"
          >
            <div className="flex items-center gap-2 mb-1">
              <span
                className={`text-xs px-1.5 py-0.5 rounded ${evidenceTypeColor(item.evidence_type)}`}
              >
                {item.evidence_type || 'link'}
              </span>
              {item.relevance_score !== null && (
                <span className="text-xs text-zinc-500">
                  rel: {item.relevance_score.toFixed(1)}
                </span>
              )}
            </div>
            {item.snippet && (
              <p className="text-xs text-zinc-300 italic mb-1">"{item.snippet}"</p>
            )}
            {item.note && <p className="text-xs text-zinc-400">{item.note}</p>}
            <p className="text-xs text-zinc-600 mt-1">
              Paper #{item.paper_id} / Idea #{item.idea_id}
            </p>
          </div>
        ))}
      </div>
    </div>
  )
}
