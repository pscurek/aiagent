import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.get_files_info import schema_get_files_info
from functions.get_file_content import schema_get_file_content
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from functions.call_function import call_function

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)

def main():
    load_dotenv()

    verbose = "--verbose" in sys.argv
    args = []
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)
        
    try:
        if not args:
            raise Exception("ivalid arguments")
    except Exception as e:
        print("Usage: python main.py <your prompt here> [--verbose]")
        sys.exit(1)

    api_key = os.environ.get("GEMINI_API_KEY")
    # Create instance of Gemini Client
    client = genai.Client(api_key=api_key)

    user_prompt = " ".join(args)
    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]
    function_responses = []
    
    for _ in range(20):
        response = client.models.generate_content(
                model = "gemini-2.5-flash", 
                contents = messages,
                config = types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt)
                )
        
        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)

        if not response.function_calls:
            print(f"\nResponse: {response.text}")
            return

        if response.function_calls is not None:
            for function_call in response.function_calls:
                # print(f"Calling function: {function_call.name}({function_call.args})")
                function_call_result = call_function(function_call, verbose)
                if not function_call_result.parts:
                    raise Exception("No function call result parts list")
                if not function_call_result.parts[0].function_response:
                    raise Exception("No function response")
                if not function_call_result.parts[0].function_response.response:
                    raise Exception("No function result")
                function_responses.append(function_call_result.parts[0])
                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")

        messages.append(types.Content(role="user", parts=function_responses))
        
        if verbose:
            print(f"User prompt: {user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count} \n")

    print("Maximum number of iterations has been reached and model has no final response")
    sys.exit(1)


if __name__ == "__main__":
    main()
