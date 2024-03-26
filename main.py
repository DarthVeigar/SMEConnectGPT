import os
import json
import random

from dotenv import load_dotenv
from openai import OpenAI
import instructor
from models import CompanyResponse, Sector, Company, ProductReponse, NeedResponse, Product, Need


def generate(open_api_key: str):
    print("Using OpenAI API Key: " + open_api_key)

    client = instructor.patch(OpenAI(api_key=open_api_key))

    sectors_of_interest = ["Manufacturing",
                           "Healthcare and Pharmaceuticals",
                           "Information Technology (IT) and Software Development",
                           "Energy and Utilities",
                           "Financial Services"]

    with open(os.path.join(os.path.dirname(__file__), "./data/sectors.json")) as file:
        sectors = json.load(file)["sectors"]
        sectors = [Sector(**sector) for sector in sectors]

    companies_per_sector = 20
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
            DO NOT USE ANY OF THE FOLLOWING WORDS IN THE COMPANY NAME:
            - "{current_sector}"
            - "example"
            - "innovative"
            - "creative"
            """

            company_name_description_prompt = f"""
            Pick one of these company names and return it along with a description of the company that is 
            very detailed and extensive in JSON. The company description should be between 2000 and 2500 characters long and contain something 
            about the company's history, what they do, and what they are known for and their sustainability efforts. Write 
            the description that is either neutral or from the company's perspective.
            """

            company = client.chat.completions.create(
                model="gpt-4",
                temperature=0.6,  # 0 = deterministic, 1 = random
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
            number_of_products = random.randint(3, 5)
            print(f"Generating {number_of_products} products for the company {current_company.name}")
            for _ in range(number_of_products):
                new_product = generate_company_product(client, current_company)
                current_company.add_product(new_product)

            # Generate needs of the company
            number_of_needs = random.randint(3, 3)
            print(f"Generating {number_of_needs} needs for the company {current_company.name}")
            for _ in range(number_of_needs):
                new_need = generate_company_need(client, current_company)
                current_company.add_need(new_need)

            # Checkpoint save companies as if the program crashes, we can continue from here
            save_companies(companies)

    # final save
    save_companies(companies)


def generate_company_need(client, company: Company) -> Need:
    company_prompt = f"""
                        The following company is called {company.name} and works in the {company.sector} sector. Its 
                        description is the following: {company.description}
                        """
    need_ideas = f"""
                    Generate a list of "needs" the company could have from an other company. Be creative in thinking about 
                    any gaps the company might have what the company might want to
                    improve or partner with. Each "need" has to have a unique and meaningful name and description.
                    """
    need_enhancement = f"""
                        Pick one of the previous "needs" at random. 
                        Make the description more elaborate and versatile. Cover technical specifications. Price 
                        range, customization options etc.
                        """
    need = client.chat.completions.create(
        model="gpt-4",
        temperature=0.6,
        response_model=NeedResponse,
        max_retries=10,
        messages=[
            {"role": "system", "content": company_prompt},
            {"role": "user", "content": need_ideas},
            {"role": "user", "content": need_enhancement},
        ]
    )
    return Need(need.name, need.description)


def generate_company_product(client, company: Company) -> Product:
    company_prompt = f"""
                The following company is called {company.name} and works in the {company.sector} sector. Its 
                description is the following: {company.description}
                """
    product_ideas = f"""
                Generate a list of possible products or services that the company could offer. Make sure the products 
                or services have a unique and meaningful name and description. 
                """
    product_enhancement = f"""
                Pick one of the previous product or services at random. 
                Make the description more elaborate and versatile. Cover technical specifications. Prise range, 
                customization options, delivery options, waiting time, etc.
                """
    product = client.chat.completions.create(
        model="gpt-4",
        temperature=0.6,
        response_model=ProductReponse,
        max_retries=10,
        messages=[
            {"role": "system", "content": company_prompt},
            {"role": "user", "content": product_ideas},
            {"role": "user", "content": product_enhancement},
        ]
    )
    return Product(product.name, product.description)


def save_companies(companies):
    json_str = json.dumps(companies, default=lambda o: o.__dict__, indent=2)
    with open(os.path.join(os.path.dirname(__file__), "data/v2/companies.json"), "w") as file:
        file.write(json_str)


if __name__ == "__main__":
    load_dotenv()
    open_api_key = os.getenv("OPENAI_API_KEY")

    generate(open_api_key)
