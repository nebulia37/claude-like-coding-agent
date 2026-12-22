"""
agent initialization: assemble the model, instructions, tools and hooks into an Agent instance
"""
import os

import pydantic_ai
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.deepseek import DeepSeekProvider

from .hooks import hooks
from .tools import TOOLS

# disable the banner printed by padantic AI on its first run to prevent it from interferring with the terminal UI
pydantic_ai.BANNER_ENABLED = False

API_KEY=os.environ.get("API_KEY")
if not API_KEY:
    raise RuntimeError("set up environment varible API_KEY")

MODEL_NAME="deepseek-flash"

model=OpenAIChatModel(
    MODEL_NAME,
    provider=DeepSeekProvider(api_key=API_KEY),
)

agent = Agent(
    model,
    instructions=(
        "You are a coding assistant. You can read and write files and execute commands to help users with programming tasks.\n"
        "Workflow: First, understand the requirements, then write the code and run tests to verify it.\n"
        "If any errors occur, fix them and rerun the tests until the solution is confirmed to work."
    ),
    tools=TOOLS,
    capabilities=[hooks],
)

