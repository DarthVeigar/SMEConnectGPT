import os
from dotenv import load_dotenv
from openai import OpenAI
import instructor
from models import CompanyResponse


def generate(open_api_key: str):
    print("Using OpenAI API Key: " + open_api_key)

    client = instructor.patch(OpenAI(api_key=open_api_key))

    sector = "toys"

    prompt = f"""
    Give me a name of a company in the {sector} sector and a description of the company that is very detailed and 
    extensive. The company description should be at least 150 words long and contain something about the company's
    history, what they do, and what they are known for and their sustainability efforts. Write the description that is 
    either neutral or from the company's perspective.
    """

    company = client.chat.completions.create(
        model="gpt-3.5-turbo",
        temperature=0.5,  # 0 = deterministic, 1 = random
        response_model=CompanyResponse,
        max_retries=3,  # number of times to retry in case the response doesn't match the response_model
        messages=[
            {
                "role": "user", "content": prompt
            }
        ]
    )

    print(company.name)
    print(company.description)


if __name__ == "__main__":
    load_dotenv()
    open_api_key = os.getenv("OPENAI_API_KEY")

    generate(open_api_key)
