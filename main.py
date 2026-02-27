import os, argparse, time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ClientError
from prompts import system_prompt
from call_function import available_functions, call_function


load_dotenv()


def generate_with_retry(client, **kwargs) -> types.GenerateContentResponse:
    for attempt in range(5):
        try:
            return client.models.generate_content(**kwargs)
        except ClientError as e:
            if e.code == 429 and attempt < 4:
                wait = 10 * (attempt + 1)
                print(f"Rate limited. Retrying in {wait}s...")
                time.sleep(wait)
            else:
                raise
    raise RuntimeError("generate_with_retry exhausted retries without returning")


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    user_prompt = args.user_prompt

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise Exception("No API Key found")

    client = genai.Client(api_key=api_key)

    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]

    if args.verbose:
        print("User prompt: ", user_prompt)

    for _ in range(20):
        response = generate_with_retry(
            client,
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
                temperature=0,
            ),
        )
        if response.usage_metadata is None:
            raise Exception("No prompt tokens available.")

        if args.verbose:
            print("Prompt tokens: ", response.usage_metadata.prompt_token_count)
            print("Response tokens: ", response.usage_metadata.candidates_token_count)

        for candidate in response.candidates or []:
            if candidate.content is not None:
                messages.append(candidate.content)

        if not response.function_calls:
            print("Response: ", response.text)
            return

        function_results = []
        for fc in response.function_calls:
            function_call_result = call_function(fc, verbose=args.verbose)
            if not function_call_result.parts:
                raise Exception("No parts in function call result")
            if function_call_result.parts[0].function_response is None:
                raise Exception("No function response in result parts")
            if function_call_result.parts[0].function_response.response is None:
                raise Exception("No response in function response")
            if args.verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
            function_results.append(function_call_result.parts[0])

        messages.append(types.Content(role="user", parts=function_results))

    print("Error: agent did not produce a final response within 20 iterations.")
    raise SystemExit(1)


if __name__ == "__main__":
    main()
