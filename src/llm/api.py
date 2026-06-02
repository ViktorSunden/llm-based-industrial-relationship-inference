
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL")

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
)

def generate_response(prompt, model=MODEL):

    print(f"Prompt: {prompt}")
    input_prompt = f"{prompt}"
    response = client.responses.create(
        model=model,
        input=input_prompt
    )
    return response.output_text

