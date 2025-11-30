import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes the given content to the file specified by the file path, from the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path of the file to be written to, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to be written to the file.",
            ),
        },
    ),
)

def write_file(working_directory, file_path, content):
    try:
        full_file_path = os.path.join(working_directory, file_path)
        if  not os.path.abspath(full_file_path).startswith(os.path.abspath(working_directory)):
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.exists(os.path.abspath(full_file_path)):
            dir_name = os.path.dirname(os.path.abspath(full_file_path))
            os.makedirs(dir_name, exist_ok=True)
        
        with open(os.path.abspath(full_file_path), 'w') as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'


    except Exception as e:
        return f"Error: {e}"