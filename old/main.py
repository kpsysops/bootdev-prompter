import os
import sys
from google import genai 
from google.genai import types
from dotenv.main import load_dotenv


def main():
    args = sys.argv[1:]
    verbose = False
    if not args:
        print('AI Code Assistant: ')
        print('\nUsage: python main.py "your prompt here"')
        print('f.e.: python3 main.py "Why are episodes 7-9 so much worse than 1-6? Use one paragraph."')
        exit(1)
    if sys.argv[-1] == "--verbose":
       args.pop()
       verbose = True
    
    
    load_dotenv()
    user_prompt = " ". join(args)
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)])
    ]

    generate_content(client, messages, user_prompt, verbose)

def generate_content(client, messages, user_prompt, verbose):

    response = client.models.generate_content(model="gemini-2.0-flash-001",contents=messages)
    print("Respones:")
    print(response.text)
    if verbose == True:
        print("User prompt: ",user_prompt)
        print("Prompt tokens:",str(response.usage_metadata.prompt_token_count))
        print("Response tokens:",str(response.usage_metadata.candidates_token_count))


if __name__ == "__main__":
    main()