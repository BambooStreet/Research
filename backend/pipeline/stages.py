from enum import Enum


class Stage(str, Enum):
    EXPLORATION = "exploration"
    REFINEMENT = "refinement"
    VALIDATION = "validation"


STAGE_TRANSITIONS = {
    Stage.EXPLORATION: Stage.REFINEMENT,
    Stage.REFINEMENT: Stage.VALIDATION,
    Stage.VALIDATION: None,
}

STAGE_MARKERS = {
    "[STAGE:REFINEMENT]": Stage.REFINEMENT,
    "[STAGE:VALIDATION]": Stage.VALIDATION,
    "[STAGE:EXPLORATION]": Stage.EXPLORATION,
}


def next_stage(current: Stage) -> Stage | None:
    return STAGE_TRANSITIONS.get(current)


def detect_stage_transition(text: str) -> Stage | None:
    """Detect stage transition marker in Claude's response text."""
    for marker, stage in STAGE_MARKERS.items():
        if marker in text:
            return stage
    return None
