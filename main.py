import os
import json
from dotenv import load_dotenv
from openai import OpenAI
import instructor
from models import CompanyResponse, Sector, Company


def generate(open_api_key: str):
    print("Using OpenAI API Key: " + open_api_key)

    client = instructor.patch(OpenAI(api_key=open_api_key))

    sectors_of_interest = ["Manufacturing",
                           "Healthcare and Pharmaceuticals",
                           "Information Technology (IT) and Software Development",
                           "Energy and Utilities",
                           "Financial Services"]

    with open(os.path.join(os.path.dirname(__file__), "data/sectors.json")) as file:
        sectors = json.load(file)["sectors"]
        sectors = [Sector(**sector) for sector in sectors]

    companies_per_sector = 1
    companies = []
    for current_sector in sectors_of_interest:
        print(f"Generating {companies_per_sector} companies for the {current_sector} sector")
        # next gets the first
        sector_description = next(sector.description for sector in sectors if sector.name == current_sector)

        sector_system_prompt = f"""
        When talking about the {current_sector} sector then I mean companies fulfill the following description:
        {sector_description}
        """

        for i in range(companies_per_sector):
            # Generate company name and description
            list_of_company_names_prompt = f"""
            Generate a list of unique and creative company names for the {current_sector} sector.
            """

            company_name_description_prompt = f"""
            Pick one of these company names and return it along with a description of the company that is 
            very detailed and extensive in JSON. The company description should be at least 150 words long and contain something 
            about the company's history, what they do, and what they are known for and their sustainability efforts. Write 
            the description that is either neutral or from the company's perspective.
            """

            company = client.chat.completions.create(
                model="gpt-3.5-turbo",
                temperature=0.5,  # 0 = deterministic, 1 = random
                response_model=CompanyResponse,
                max_retries=5,  # number of times to retry in case the response doesn't match the response_model
                messages=[
                    {"role": "system", "content": sector_system_prompt},
                    {"role": "user", "content": list_of_company_names_prompt},
                    {"role": "user", "content": company_name_description_prompt},
                ]
            )
            companies.append(Company(
                name=company.name,
                description=company.description,
                sector=current_sector
            ))

            # Generate products and services of the company

            # Generate needs of the company

    for company in companies:
        print(company.name)
        print(company.description)


if __name__ == "__main__":
    load_dotenv()
    open_api_key = os.getenv("OPENAI_API_KEY")

    generate(open_api_key)
