
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL")

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
)

def generate_response(prompts, model=MODEL, prompt_strategy=None):

    responses = []

    for prompt in prompts:
        print(f"Prompt: {prompt}")
        input_prompt = f"{prompt_strategy} {prompt}"
        response = client.responses.create(
            model=model,
            input=input_prompt
        )
        responses.append(response.output_text)

    return responses

