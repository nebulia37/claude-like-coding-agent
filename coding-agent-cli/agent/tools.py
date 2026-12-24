"""
The coding agent uses three tools: file reading, file writing, and shell command execution
"""

import subprocess

def read_file(path: str) ->str:
    """
    read the content of specifc file
    """
    try: 
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"error: file {path} not exist"

def write_file(path: str, content: str) ->str:
    """
    write the content to the specific file
    """
    with open(path, 'w', encoding="utf-8") as f:
        f.write(content)
    return f"already written to {path}"

def run_command(command: str) -> str:
    """
    execute one shell command and return
    """
    try:
        result = subprocess.run(
            command, shell = True, capture_output=True, text=True, errors="replace", timeout=10
        )
        output=result.stdout
        if result.returncode != 0:
            output += f"\n error: {result.stderr}"
        return output if output.strip() else "[Command executed successfully with no output]"
    except subprocess.TimeoutExpired:
        return "[error] command execution timed out (10 seconds)"

# Pydantic AI support tools = [plain_function], automatically generating a JSON Schema from the function signature and docstring.
TOOLS = [read_file, write_file, run_command]