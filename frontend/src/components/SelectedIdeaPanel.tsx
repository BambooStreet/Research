import type { Artifact, Stage } from '../types'
import type { ExplorationCandidate, RefinementArtifact, ValidationArtifact } from '../types'

interface Props {
  artifacts: Artifact[]
  currentStage: Stage
}

export function SelectedIdeaPanel({ artifacts, currentStage }: Props) {
  if (artifacts.length === 0) {
    return (
      <div className="p-4 text-zinc-500 text-sm">
        No artifacts yet. Start a conversation to generate research candidates.
      </div>
    )
  }

  // Get latest artifact per stage
  const latest = artifacts[0]
  let content: unknown = null
  try {
    content = JSON.parse(latest.content_json)
  } catch {
    return <div className="p-4 text-zinc-500 text-sm">Failed to parse artifact.</div>
  }

  if (latest.artifact_type === 'exploration') {
    const data = content as { topic: string; candidates: ExplorationCandidate[] }
    return (
      <div className="p-4">
        <h3 className="text-sm font-semibold text-zinc-300 mb-2">
          Exploration: {data.topic}
        </h3>
        <p className="text-xs text-zinc-500 mb-3">
          {data.candidates?.length || 0} candidates found
        </p>
        {data.candidates?.map((c, i) => (
          <div key={i} className="mb-2 p-2 bg-zinc-800 rounded border border-zinc-700">
            <p className="text-xs font-medium text-zinc-200">{c.candidate_title}</p>
            <p className="text-xs text-zinc-400 mt-1">{c.summary}</p>
            <div className="flex gap-2 mt-1">
              <span className="text-xs text-zinc-500">N:{c.novelty_score}</span>
              <span className="text-xs text-zinc-500">F:{c.feasibility_score}</span>
            </div>
          </div>
        ))}
      </div>
    )
  }

  if (latest.artifact_type === 'refinement') {
    const data = content as RefinementArtifact
    return (
      <div className="p-4">
        <h3 className="text-sm font-semibold text-zinc-300 mb-2">Refined Idea</h3>
        <div className="space-y-2 text-xs">
          <div>
            <span className="text-zinc-500">Research Question:</span>
            <p className="text-zinc-200 mt-1">{data.refined_research_question}</p>
          </div>
          <div>
            <span className="text-zinc-500">Hypothesis:</span>
            <p className="text-zinc-200 mt-1">{data.hypothesis}</p>
          </div>
          <div>
            <span className="text-zinc-500">Novelty Claim:</span>
            <p className="text-zinc-200 mt-1">{data.novelty_claim}</p>
          </div>
          <div>
            <span className="text-zinc-500">Risks:</span>
            <ul className="list-disc list-inside text-zinc-300 mt-1">
              {data.main_risks?.map((r, i) => <li key={i}>{r}</li>)}
            </ul>
          </div>
        </div>
      </div>
    )
  }

  if (latest.artifact_type === 'validation') {
    const data = content as ValidationArtifact
    return (
      <div className="p-4">
        <h3 className="text-sm font-semibold text-zinc-300 mb-2">Validation Plan</h3>
        <div className="space-y-2 text-xs">
          <div>
            <span className="text-zinc-500">Minimal Experiment:</span>
            <p className="text-zinc-200 mt-1">{data.minimal_experiment}</p>
          </div>
          <div>
            <span className="text-zinc-500">Success Signal:</span>
            <p className="text-green-400 mt-1">{data.success_signal}</p>
          </div>
          <div>
            <span className="text-zinc-500">Kill Criteria:</span>
            <ul className="list-disc list-inside text-red-400 mt-1">
              {data.kill_criteria?.map((k, i) => <li key={i}>{k}</li>)}
            </ul>
          </div>
        </div>
      </div>
    )
  }

  return <div className="p-4 text-zinc-500 text-sm">Unknown artifact type.</div>
}
