"""
Hooks attached to the agent capture metedata for each model API call.
Before each iteration of run_sync, the main loop clears api_call_log. After execution completes, it snapshots the log into SessionState.
The /api-detail command then displays all API calls made during that iteration to the user.
"""
from dataclasses import dataclass, field
from typing import Any

from pydantic_ai.capabilities import Hooks

@dataClass
class ApiCall:
    """
    metadata for a single model API call. before_model_request creates the record and populates the first half, while after_model_request fills in the remaining fields.
    """
    # request side field
    model: str
    message_count: int
    # the last part of the last message in the messages sent to the model in this API call
    last_part: Any
    tools: list
    # response side field (populated by the after hook )
    finish_reason: str = ""
    parts_kinds: list = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0

# the main loop clears it before each run_sync iteration
api_call_log: list[ApiCall] = []

hooks = Hooks()

@hooks.on.before.model_request
async def _record_request(ctx, request_context):
    """
    create a ApiCall record before each model API call is made 
    """
    msgs = list(request_context.messages)
    last_part = msgs[-1].parts[-1] if msgs and msgs[-1].parts else None
    try:
        tool_names = [t.name for t in request_context.model_request_parameters.function_tools]
    except AttributeError:
        tool_names = []
    api_call_log.append(ApiCall)(
        model=request_context.model.model_name,
        messages_count=len(msgs),
        last_part=last_part,
        tools=tool_names,
    )
    return request_context

@hooks.on.after_model_request
async def _record_response(ctx, request_context, response):
    """
    after each model call returns, populate the response field of the corresponding ApiCall record.
    """
    if api_call_log:
        call = api_call_log[-1]
        call.finish_reason=str(response.finish_reason) if response.finish_reason else "unknown"
        call.parts_kinds=[p.part_kind for p in response.parts]
        call.input_tokens=response.usage.input_tokens
        call.output_tokens=response.usage.output_tokens
    return response