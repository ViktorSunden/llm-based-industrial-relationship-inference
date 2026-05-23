
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
MODEL = os.getenv("OPENAI_MODEL")

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
)

def generate_response(prompts, model=MODEL):
    response = client.responses.create(
        model=model,
        input=prompts
    )
    return response.output_text

respones = generate_response("Hello, how are you?")
print(respones)