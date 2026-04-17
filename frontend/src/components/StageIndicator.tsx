import type { Stage } from '../types'

interface Props {
  currentStage: Stage
}

const STAGES: { key: Stage; label: string; labelKo: string }[] = [
  { key: 'exploration', label: 'Exploration', labelKo: 'Explore' },
  { key: 'refinement', label: 'Refinement', labelKo: 'Refine' },
  { key: 'validation', label: 'Validation', labelKo: 'Validate' },
]

export function StageIndicator({ currentStage }: Props) {
  const currentIdx = STAGES.findIndex((s) => s.key === currentStage)

  return (
    <div className="flex items-center gap-1 px-4 py-2 bg-zinc-900 border-b border-zinc-700">
      {STAGES.map((stage, idx) => {
        const isActive = stage.key === currentStage
        const isPast = idx < currentIdx
        return (
          <div key={stage.key} className="flex items-center">
            {idx > 0 && (
              <div
                className={`w-8 h-0.5 mx-1 ${
                  isPast ? 'bg-green-500' : 'bg-zinc-600'
                }`}
              />
            )}
            <div
              className={`px-3 py-1 rounded-full text-xs font-medium transition-colors ${
                isActive
                  ? 'bg-blue-600 text-white'
                  : isPast
                    ? 'bg-green-600/20 text-green-400 border border-green-600'
                    : 'bg-zinc-800 text-zinc-500 border border-zinc-700'
              }`}
            >
              {stage.labelKo}
            </div>
          </div>
        )
      })}
    </div>
  )
}
