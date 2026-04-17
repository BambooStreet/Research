"""Stage-specific artifact schemas.

Each stage produces a structured artifact stored as JSON in the artifacts table.
Claude is instructed to output these as structured JSON blocks within its response.
"""

from pydantic import BaseModel, Field


class ExplorationCandidate(BaseModel):
    candidate_title: str
    problem_statement: str
    summary: str
    key_papers: list[str] = Field(description="List of paper IDs (external_id)")
    novelty_score: int = Field(ge=1, le=5)
    feasibility_score: int = Field(ge=1, le=5)
    validation_ease_score: int = Field(ge=1, le=5)
    why_it_matters: str


class ExplorationArtifact(BaseModel):
    topic: str
    candidates: list[ExplorationCandidate]


class RefinementArtifact(BaseModel):
    refined_research_question: str
    hypothesis: str
    related_work_summary: str
    differentiation: str
    strongest_baselines: list[str]
    main_risks: list[str]
    novelty_claim: str
    supporting_paper_ids: list[str] = Field(
        description="Paper IDs backing the novelty claim"
    )


class ValidationArtifact(BaseModel):
    minimal_experiment: str
    success_signal: str
    failure_modes: list[str]
    kill_criteria: list[str]
    continue_criteria: list[str]


ARTIFACT_SCHEMAS = {
    "exploration": ExplorationArtifact,
    "refinement": RefinementArtifact,
    "validation": ValidationArtifact,
}
