""" external code only needs to interact with:
agent: the agent instance with tools and hooks already configured
MODEL_NAME: the name of the currently used model (used by /status command)
api_call_log: metadata about API calls collected during agent's main loop execution (used by the /api-detail command)
apiCall: the data structure representing a single API call

The submodules (tools/hooks/core) are implementation details and do not need to be imported directly.
"""

from .core import agent, MODEL_NAME
from .hooks import api_call_log, ApiCall

__all__ = ['agent', 'MODEL_NAME', 'api_call_log', "ApiCall"]
