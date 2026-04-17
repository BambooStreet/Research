export interface Session {
  id: string
  title: string
  current_stage: Stage
  created_at: string
  updated_at: string
}

export type Stage = 'exploration' | 'refinement' | 'validation'

export interface Message {
  id: number
  role: 'user' | 'assistant'
  content: string
  stage: Stage
  created_at: string
}

export interface SSEEvent {
  type: 'text_delta' | 'tool_status' | 'tool_result' | 'stage_change' | 'artifact_saved' | 'done' | 'error'
  data: unknown
}

export interface Artifact {
  id: number
  session_id: string
  stage: Stage
  artifact_type: string
  content_json: string
  version: number
  created_at: string
}

export interface EvidenceItem {
  id: number
  session_id: string
  idea_id: number | null
  paper_id: number | null
  evidence_type: string
  snippet: string
  note: string
  relevance_score: number | null
}

export interface Paper {
  id: number
  source_type: 'api' | 'user_uploaded'
  external_id: string | null
  title: string
  abstract: string
  authors: string
  year: number | null
  url: string
  citation_count: number | null
}

export interface ExplorationCandidate {
  candidate_title: string
  problem_statement: string
  summary: string
  key_papers: string[]
  novelty_score: number
  feasibility_score: number
  validation_ease_score: number
  why_it_matters: string
}

export interface ExplorationArtifact {
  topic: string
  candidates: ExplorationCandidate[]
}

export interface RefinementArtifact {
  refined_research_question: string
  hypothesis: string
  related_work_summary: string
  differentiation: string
  strongest_baselines: string[]
  main_risks: string[]
  novelty_claim: string
  supporting_paper_ids: string[]
}

export interface ValidationArtifact {
  minimal_experiment: string
  success_signal: string
  failure_modes: string[]
  kill_criteria: string[]
  continue_criteria: string[]
}
