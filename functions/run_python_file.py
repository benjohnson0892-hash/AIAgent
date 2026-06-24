import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute Python files with optional arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Execute Python files with optional arguments",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="Optional arguments to pass to the script",
            )
        },
        required=["file_path"]
    ),
)

def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:

    try:
        abs_working_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(abs_working_dir, file_path))
        if os.path.commonpath([abs_working_dir, target_file]) != abs_working_dir:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", target_file]
        if args:
            command.extend(args)
        subpro = subprocess.run(command, cwd=abs_working_dir, capture_output=True, text=True, timeout=30)
        output = []
        if subpro.returncode != 0:
            output.append(f"Process exited with code {subpro.returncode}")
        if subpro.stdout == "" and subpro.stderr == "":
            output.append("No output produced")
        if subpro.stdout:
            output.append(f'STDOUT:\n{subpro.stdout}')
        if subpro.stderr:
            output.append(f'STDERR:\n{subpro.stderr}')
        return "\n".join(output)
    except Exception as e:
        return f"Error: executing Python file: {e}"


