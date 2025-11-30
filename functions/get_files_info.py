import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
	try:
		full_path = os.path.join(working_directory, directory)
		if  not os.path.abspath(full_path).startswith(os.path.abspath(working_directory)):
			return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

		if not os.path.isdir(os.path.abspath(full_path)):
			return f'Error: "{directory}" is not a directory'

		output = []

		for item in os.listdir(os.path.abspath(full_path)):
			abs_item_path = os.path.abspath(os.path.join(full_path, item))
			output.append(f"- {item}: file_size={os.path.getsize(abs_item_path)}, is_dir={os.path.isdir(abs_item_path)}")

		return "\n".join(output)

	except Exception as e:
		return f"Error: {e}"
