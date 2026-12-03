import os, argparse, json
from dotenv import load_dotenv
from openai import OpenAI
from prompts import system_prompt
from call_function import available_functions
from call_function import call_function



def run_agent(client, messages, verbose=False):
    """Run the agent loop: call the model, execute tool calls, repeat until final response."""

    for iteration in range(20):
        response = client.chat.completions.create(
            model="openrouter/free",
            messages=messages,
            tools=available_functions,
            temperature=0,
        )

        response_message = response.choices[0].message
        messages.append(response_message)

        if verbose:
            print (f"User prompt: {messages[1]['content']}")
            print (f"Prompt tokens: {response.usage.prompt_tokens if response.usage else 'N/A'}")
            print (f"Reponse tokens: {response.usage.completion_tokens if response.usage else 'N/A'}")

        if response_message.tool_calls:
            for tool_call in response_message.tool_calls:
                result_message = call_function(tool_call, verbose=verbose)
                if not result_message.get("content"):
                    raise RuntimeError("Function call returned empty content")
                if verbose:
                    print (f"-> {result_message['content']}")
                messages.append(result_message)
        else:
            # No more tools to call - this is the final response
            return response_message.content

    # If we get here, we hit the iteration limit without a final response
    print ("Error: Agent reached maximum number of iterations (20) without producing a final response.")
    raise SystemExit(1)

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

    final_response = run_agent(client, messages, verbose=args.verbose)
    print (final_response)

if __name__ == "__main__":
    main()


