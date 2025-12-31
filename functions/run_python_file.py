import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    abs_wd = os.path.abspath(working_directory)
    full_path = os.path.abspath(os.path.join(working_directory, file_path))

    if not full_path.startswith(abs_wd):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(full_path):
        return f'Error: File "{file_path}" not found.'
    if not full_path.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file.'

    script_args = ["python", file_path] + args
    try:
        result = subprocess.run(
            script_args,
            timeout=30,
            capture_output=True,
            text=True,
            cwd=abs_wd
            )
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
    output = []

    if result.stdout:
        output.append(f'STDOUT: {result.stdout}')
    if result.stderr:
        output.append(f'STDERR: {result.stderr}')
    if result.returncode != 0:
        output.append(f'Process exited with code {result.returncode}')
    if output:
        return "\n".join(output)
    else:
        return "No output produced."

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file with optional arguments located at the specified path, constrained to the working directory. The arguments for the python file are specified by args.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the python file to be executed, relative to the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Optional arguments to pass to the Python file.",
                ),
                description="Optional arguments to pass to the Python file.",
            ),
        },
    ),
)

