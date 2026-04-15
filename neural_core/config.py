"""NeuralCore configuration."""
import os

# Default database path
NEURAL_CORE_DB_PATH = os.path.join(os.path.dirname(__file__), "data", "neural_core.db")

# Memory management
DREAM_INTERVAL_HOURS = 4      # How often to run dream cycle
SHORT_TERM_HOURS = 2          # Short-term memory expiry
RETRIEVAL_LIMIT = 5           # Max results per recall query
