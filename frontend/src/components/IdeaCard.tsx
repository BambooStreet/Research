import type { ExplorationCandidate } from '../types'

interface Props {
  candidate: ExplorationCandidate
  index: number
  onSelect?: (candidate: ExplorationCandidate) => void
}

function ScoreBadge({ label, score }: { label: string; score: number }) {
  const color =
    score >= 4 ? 'text-green-400' : score >= 3 ? 'text-amber-400' : 'text-red-400'
  return (
    <span className={`text-xs ${color}`}>
      {label}: {score}/5
    </span>
  )
}

export function IdeaCard({ candidate, index, onSelect }: Props) {
  return (
    <div className="border border-zinc-700 rounded-lg p-3 mb-2 bg-zinc-800/50 hover:bg-zinc-800 transition-colors">
      <div className="flex items-start justify-between mb-1">
        <h4 className="text-sm font-medium text-zinc-100">
          {index + 1}. {candidate.candidate_title}
        </h4>
        {onSelect && (
          <button
            onClick={() => onSelect(candidate)}
            className="text-xs px-2 py-1 bg-blue-600 hover:bg-blue-500 rounded"
          >
            Select
          </button>
        )}
      </div>
      <p className="text-xs text-zinc-400 mb-2">{candidate.problem_statement}</p>
      <p className="text-xs text-zinc-300 mb-2">{candidate.summary}</p>
      <div className="flex gap-3 mb-1">
        <ScoreBadge label="Novel" score={candidate.novelty_score} />
        <ScoreBadge label="Feasible" score={candidate.feasibility_score} />
        <ScoreBadge label="Ease" score={candidate.validation_ease_score} />
      </div>
      {candidate.key_papers.length > 0 && (
        <p className="text-xs text-zinc-500 mt-1">
          Papers: {candidate.key_papers.join(', ')}
        </p>
      )}
    </div>
  )
}
