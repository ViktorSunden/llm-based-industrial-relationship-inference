
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("OPENAI_MODEL")
api_key=os.getenv("OPENAI_API_KEY")

if MODEL is None:
    raise EnvironmentError(
        "OPENAI_MODEL not found. Please set it as an environment variable."
    )

if not api_key:
    raise EnvironmentError(
        "OPENAI_API_KEY not found. Please set it as an environment variable."
    )

client = OpenAI(
    api_key=api_key
)

# ----------------------------------------------------------
# Function to generate a response from the OpenAI API
# ----------------------------------------------------------
def generate_response(prompt, model=MODEL):

    input_prompt = f"{prompt}"
    response = client.responses.create(
        model=model,
        input=input_prompt
    )
    return response.output_text

