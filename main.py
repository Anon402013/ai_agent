import os, argparse
from dotenv import load_dotenv
from openai import OpenAI
from prompts import system_prompt

def main():
   # print("Hello from ai-agent!")

    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")

    if not api_key:
        raise RuntimeError("Key Not Found")

    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
    )

    parser = argparse.ArgumentParser(description="ChatBot")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    args = parser.parse_args()

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.user_prompt},
    ]

    response = client.chat.completions.create(
        model="openrouter/free",
        messages=messages,
        temperature=0,
    )

    usage = response.usage

    if usage is None:
        raise RuntimeError("Token Usage Not Available")

    if args.verbose:

        print (f"User prompt: {args.user_prompt}")
        print (f"Prompt tokens: {usage.prompt_tokens}")
        print (f"Response tokens: {usage.completion_tokens}")

    print (response.choices[0].message.content)


if __name__ == "__main__":
    main()

