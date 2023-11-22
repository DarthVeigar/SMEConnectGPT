import os
from dotenv import load_dotenv
from openai import OpenAI
import instructor
from models import CompanyResponse

def generate(open_api_key: str):
    print("Using OpenAI API Key: " + open_api_key)

    client = instructor.patch(OpenAI(api_key=open_api_key))

    company = client.chat.completions.create(
        model="gpt-3.5-turbo",
        response_model=CompanyResponse,
        max_retries=3,
        messages=[
            {"role": "user", "content": "Give me a company name that sells toys and a description of the company."},
        ]
    )

    print(company.name)
    print(company.description)


if __name__ == "__main__":
    load_dotenv()
    open_api_key = os.getenv("OPENAI_API_KEY")

    generate(open_api_key)
