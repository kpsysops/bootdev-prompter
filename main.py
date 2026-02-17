import os
import argparse
from time import sleep
from google import genai
from google.genai import types
from dotenv import load_dotenv
from prompts import system_prompt
from call_function import available_functions, call_function

def main():
    #print("Hello from genai!")

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key is None:
        raise RuntimeError("No API Key")
    client = genai.Client(api_key=api_key)


    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str,help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    
    #contents = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
    #contents = args.user_prompt
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    for _ in range(5): # Should be 20!
        test_respose = client.models.generate_content(
            model="gemini-2.5-flash", 
            #model="gemma-3-2b",
            contents=messages,
            config=types.GenerateContentConfig(tools=[available_functions],system_instruction=system_prompt,temperature=0)) # previously contens=contents
        for candidate in test_respose.candidates:
            messages.append(candidate.content)

        if args.verbose:
            print(f"User prompt: {messages}")
            print(f"Prompt tokens: {test_respose.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {test_respose.usage_metadata.total_token_count}")
        if test_respose.function_calls != None:
            function_results = []
            for function_call in test_respose.function_calls:
                #print(f"Calling function: {function_call.name}({function_call.args})")
                result = call_function(function_call, args.verbose)
                if not result.parts:
                    raise Exception("Error: Result Part Empty")
                if not result.parts[0].function_response:
                    raise Exception("Error: Function Response missing")
                if not result.parts[0].function_response.response:
                    raise Exception("Error: Function Response response filed is missing")
                if args.verbose:
                    print(f"-> {result.parts[0].function_response.response}")
                function_results.append(result.parts[0])
            messages.append(types.Content(role="user", parts=function_results))
            sleep(20) # added to not excide RPM
        else:
            print("Response:")
            print(test_respose.text)
            break
    else:
        print("Error: Max iterations reached")
        exit(1)
if __name__ == "__main__":
    main()
