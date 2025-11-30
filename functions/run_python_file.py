import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes the python file specified by the file path with optional arguments, from the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path of the file to be executed, relative to the working directory.",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):

    print(f"Running {working_directory}, {file_path}, {args}\n")

    try:
        full_file_path = os.path.join(working_directory, file_path)
        abs_wd_path = os.path.abspath(working_directory)
        abs_full_path = os.path.abspath(full_file_path)

        if not abs_full_path.startswith(abs_wd_path):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.exists(abs_full_path):
            return f'Error: File "{file_path}" not found.'
        
        if not file_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file.'
        
        output = subprocess.run(['python3', abs_full_path, *args], cwd=abs_wd_path, timeout=30, capture_output=True, text=True)

        output_string =  f"STDOUT:\n{output.stdout}STDERR:\n{output.stderr}"

        if (len(output.stdout) == 0) and (len(output.stderr) == 0):
            return "No output produced."
        
        if output.returncode != 0:
            output_string += f'\nProcess exited with code {output.returncode}'
        
        return output_string



    except Exception as e:
        return f"Error: executing Python file: {e}"