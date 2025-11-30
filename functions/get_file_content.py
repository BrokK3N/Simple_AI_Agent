import os
from config import MAX_CHAR_LENGTH
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads content from the file specified by the file path, from the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path of the file from which content is to be read, relative to the working directory.",
            ),
        }
    ),
)

def get_file_content(working_directory, file_path):
    try:
        full_file_path = os.path.join(working_directory, file_path)
        if  not os.path.abspath(full_file_path).startswith(os.path.abspath(working_directory)):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(os.path.abspath(full_file_path)):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        with open(os.path.abspath(full_file_path), 'r') as f:
            file_content = f.read(MAX_CHAR_LENGTH)
            return file_content

    except Exception as e:
        return f"Error: {e}"
    
