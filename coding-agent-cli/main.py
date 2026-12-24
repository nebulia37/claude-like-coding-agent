from prompt_toolkit import PromptSession
from pydantic_ai.usage import UsageLimits
from pydantic_graph import End
from pydantic_ai import Agent
import asyncio


from agent import agent, MODEL_NAME, api_call_log
from ui.commands import(
    COMMANDS,
    SessionState,
    console,
    print_agent_steps,
    print_divider,
    print_welcome_banner
)

prompt_session = PromptSession()

# PromptSession is more convenient than python's built-in input() because it supports:
# cursor navigation: use the left and right arrows keys to move the cursor and edit text.
# input history: remembers previously entered commands during the current session.
# history navigation: use the up and down arrow keys to browser previous inputs
def read_user_input():
    """
    Print the top horizontal line and read a line of user input. After the user presses Enter, print a bottom horizontal line so that the input is visually enclosed by top and bottom borders in the scrollback history.

    Return None to indicate that the user wants to exit (Ctrl-C / Ctrl-D).
    """
    print_divider()
    try:
        user_input=prompt_session.prompt("> ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None
    print_divider()
    return user_input

def handle_command(user_input, state):
    """
    handle the command start with /
    return pass: the input is not a command. the main loop continues and passes it to the agent
    return continue: the command has beedn handled. The main loop skips to the next iteration.
    return break: the command request that the main loop exit
    """
    if not user_input.startswith("/"):
        return "pass"
    cmd_name = user_input[1:].split()[0]
    command = COMMANDS.get(cmd_name)
    if command is None:
        console.print(f"nknown command: /{cmd_name}. Type /help to see available commands.")
        return "continue"
    return "continue" if command.handler(state) else "break"

def apply_result(state, result):
    state.history = result.all_messages()
    usage = result.usage
    state.input_tokens += usage.input_tokens
    state.output_tokens += usage.output_tokens
    state.last_api_calls = list(api_call_log)
    print_agent_steps(result.new_messages())

async def run_agent_loop(user_input, state):
    api_call_log.clear()

    async with agent.iter(
        user_input, message_history=state.history,
        usage_limits = UsageLimits(request_limit=None)
    ) as run:
        node = run.next_node
        while not isinstance(node,End):
            node = await run.next(node)

            if Agent.is_call_tools_node(node):
                for part in node.model_response.parts:
                    print(part)

            if Agent.is_model_request_node(node):
                for part in node.request.parts:
                    if part.part_kind=="tool-return":
                        print(part)

            #print("Node:", node)
            #print("Node type:", type(node))
            #print("Run result:", run.result)
        
        apply_result(state, run.result)
        console.print()

def main():
    state = SessionState(model_name=MODEL_NAME)
    print_welcome_banner("Coding Agent")

    while True:
        user_input = read_user_input()
        if user_input is None:
            break
        if not user_input:
            continue

        action = handle_command(user_input, state)
        if action == "break":
            break
        if action == "continue":
            continue
        

        asyncio.run(run_agent_loop(user_input, state))

if __name__ == "__main__":
    main()
