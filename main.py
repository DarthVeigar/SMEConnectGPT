import os
import json
import random

from dotenv import load_dotenv
from openai import OpenAI
import instructor
from models import CompanyResponse, Sector, Company, ProductReponse, NeedResponse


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

    companies_per_sector = 5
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
            Generate a list of company names that are unique and creative. The companies work in {current_sector} sector. 
            Do not use any names that have the word "innovative" or "creative" in them.
            """

            company_name_description_prompt = f"""
            Pick one of these company names and return it along with a description of the company that is 
            very detailed and extensive in JSON. The company description should be between 2500 and 3000 characters long and contain something 
            about the company's history, what they do, and what they are known for and their sustainability efforts. Write 
            the description that is either neutral or from the company's perspective.
            """

            company = client.chat.completions.create(
                model="gpt-3.5-turbo",
                temperature=0.8,  # 0 = deterministic, 1 = random
                response_model=CompanyResponse,
                max_retries=10,  # number of times to retry in case the response doesn't match the response_model
                messages=[
                    {"role": "system", "content": sector_system_prompt},
                    {"role": "user", "content": list_of_company_names_prompt},
                    {"role": "user", "content": company_name_description_prompt},
                ]
            )
            current_company = Company(
                name=company.name,
                description=company.description,
                sector=current_sector
            )
            companies.append(current_company)

            # Generate products and services of the company
            number_of_products = random.randint(1, 5)
            print(f"Generating {number_of_products} products for the company {company.name}")
            for _ in range(number_of_products):
                product_ideas = f"""
                Given the following company name and description, generate a possible product or service that 
                the company could offer. 
                {company.name}
                {company.description}
                """

                product_enhancement = f"""
                Enhance the product description by adding more details to it. 
                Make the description more elaborate and versatile. Cover technical specifications. Prise range, 
                customization options, delivery options, waiting time, etc. Be creative in thinking about any missing 
                product or service attributes.
                """

                product = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    temperature=0.8,
                    response_model=ProductReponse,
                    max_retries=10,
                    messages=[
                        {"role": "user", "content": product_ideas},
                        {"role": "user", "content": product_enhancement},
                    ]
                )

                current_company.add_product(product)

            # Generate needs of the company
            number_of_needs = random.randint(1, 3)
            print(f"Generating {number_of_needs} needs for the company {company.name}")
            for _ in range(number_of_products):
                need_ideas = f"""
                            Given the following company name and description, generate a need the company could have 
                            from an other company. Be creative in thinking about any gaps the company might have. 
                            A need has to have a name and description.
                            {company.name}
                            {company.description}
                            """

                need_enhancement = f"""
                            Enhance the description by adding more details to it. 
                            Make the description more elaborate and versatile. Cover technical specifications. Prise 
                            range, customization options. 
                            """

                need = client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    temperature=0.8,
                    response_model=NeedResponse,
                    max_retries=10,
                    messages=[
                        {"role": "user", "content": need_ideas},
                        {"role": "user", "content": need_enhancement},
                    ]
                )

                current_company.add_need(need)

            # Checkpoint save companies as if the program crashes, we can continue from here
            save_companies(companies)

    # final save
    save_companies(companies)


def save_companies(companies):
    json_str = json.dumps(companies, default=lambda o: o.__dict__, indent=4)
    with open(os.path.join(os.path.dirname(__file__), "data/v1/companies.json"), "w") as file:
        file.write(json_str)


if __name__ == "__main__":
    load_dotenv()
    open_api_key = os.getenv("OPENAI_API_KEY")

    generate(open_api_key)
