import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions
from call_function import call_function


def main() -> None:
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set")

    parser = argparse.ArgumentParser(description="Simple AI Agent")
    parser.add_argument("UserInput", type=str, help="User Prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    

    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.UserInput)]),
    ]
    client = genai.Client(api_key=api_key)
    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=messages, 
            config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt),
        )
        for candidate in response.candidates:
            messages.append(candidate.content)

        if not response.usage_metadata:
            raise RuntimeError("No usage metadata in response")

        if args.verbose:
            print(f"User prompt: {args.UserInput}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
        if not response.function_calls:
            print(response.text)
            return 
        else:
            function_response = []
            for f in response.function_calls:
                function_call_result = call_function(f, args.verbose)
                if function_call_result.parts[0] == None:
                    raise Exception("Error: Function response is None")
                if function_call_result.parts[0].function_response == None:
                    raise Exception("Error: Function response is None")
                if function_call_result.parts[0].function_response.response == None:
                    raise Exception("Error: Function response is None")
                function_response.append(function_call_result.parts[0])
                if args.verbose == True:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_response))
    print("Agent failed to complete within the iteration limit")
                

if __name__ == "__main__":
    main()