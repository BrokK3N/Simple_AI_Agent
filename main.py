import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.write_file import schema_write_file
from functions.run_python_file import schema_run_python_file
from functions.call_function import call_function

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
		schema_get_file_content,
		schema_write_file,
		schema_run_python_file
    ]
)


def main():
	print("Hello from ai-agent!")

	if len(sys.argv) <= 1:
		print("No prompt given. Exiting...")
		exit(1)

	user_prompt = sys.argv[1]

	messages = [
		types.Content(role="user", parts=[types.Part(text=user_prompt)]),
	]

	load_dotenv()

	system_prompt = """
	You are a helpful AI coding agent.

	When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

	- List files and directories
	- Read file contents
	- Execute Python files with optional arguments
	- Write or overwrite files

	All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
	
	Try to fix the existing code by making as little changes as possible first, instead of making new files or completely overwriting entire existing files.
	Do not hard code the result of the code for specific expressions like 3 + 7 * 2. The code must still work for arbitrary expressions.
	Preserve the CLI behavior and JSON output format.

	
    The calculator CLI entrypoint is calculator/main.py. Preserve its structure and behavior.
    Expression parsing and operator precedence are implemented in calculator/pkg/calculator.py; focus fixes there.

	"""

	api_key = os.environ.get("GEMINI_API_KEY")

	client  = genai.Client(api_key=api_key)

	count = 0

	while count < 20:
		try:
			response = client.models.generate_content(model="gemini-2.0-flash-001", contents=messages, config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt),)
			has_function_call = False
			if response.usage_metadata is not None:
				prompt_tokens = response.usage_metadata.prompt_token_count
				response_tokens = response.usage_metadata.candidates_token_count
			else:
				raise RuntimeError("API request has failed")
			for can in response.candidates:
				for part in can.content.parts:
					if getattr(part, "function_call", None) is not None:
						has_function_call = True
						break
				if has_function_call is True:
					break
			if (not has_function_call) and ((response.text is not None) and (response.text != "")):
				print(f"Prompt tokens: {prompt_tokens}")
				print(f"Response tokens: {response_tokens}")
				print(response.text)
				break
			if len(response.candidates) != 0:
				for candidate in response.candidates:
					messages.append(candidate.content)
			
			function_call_responses = []
	
			if response.function_calls:
				for fc in response.function_calls:
					f_c_r = call_function(fc, verbose="--verbose" in sys.argv)
					if (not f_c_r.parts):
						raise Exception("missing function response")
					elif (not f_c_r.parts[0].function_response):
						raise Exception("missing function response")
					elif (not f_c_r.parts[0].function_response.response):
						raise Exception("missing function response")
					else:
						function_call_responses.append(f_c_r.parts[0])
						if "--verbose" in sys.argv:
							print(f"-> {f_c_r.parts[0].function_response.response}")
				messages.append(types.Content(role="user", parts = function_call_responses))
			
			count += 1
			
		except Exception as e:
			print(f"Error: {e}")
			break

	

	if "--verbose" in sys.argv:
		print(f"User prompt: {user_prompt}")
		print(f"Prompt tokens: {prompt_tokens}")
		print(f"Response tokens: {response_tokens}")


if __name__ == "__main__":
	main()
