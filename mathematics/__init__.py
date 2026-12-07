"""Mathematics layer: symbolic engine, data models and the three problems."""
from .integration_engine import IntegrationEngine, default_engine
from .models import MathEngineError, Solution, Step
from .problem_one import ProblemOne
from .problem_three import ProblemThree
from .problem_two import ProblemTwo


def create_problems(engine: IntegrationEngine | None = None) -> list:
    """The ordered list of problems presented by the application."""
    engine = engine or default_engine()
    return [ProblemOne(engine), ProblemTwo(engine), ProblemThree(engine)]


__all__ = [
    "IntegrationEngine",
    "MathEngineError",
    "ProblemOne",
    "ProblemThree",
    "ProblemTwo",
    "Solution",
    "Step",
    "create_problems",
    "default_engine",
]
