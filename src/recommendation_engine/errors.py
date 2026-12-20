"""Error hierarchy for the recommendation engine."""
class RecommendationError(Exception):
    """Base error."""
class ValidationError(RecommendationError, ValueError):
    """Invalid input data."""
class NotFoundError(RecommendationError, KeyError):
    """Referenced entity does not exist."""
class DuplicateError(RecommendationError, ValueError):
    """Duplicate identifier."""
class ConfigurationError(RecommendationError, ValueError):
    """Invalid engine configuration."""
class PersistenceError(RecommendationError, IOError):
    """Save or load failure."""
