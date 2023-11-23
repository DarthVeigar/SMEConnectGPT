from pydantic import BaseModel


class CompanyResponse(BaseModel):
    name: str
    description: str


class ProductReponse(BaseModel):
    name: str
    description: str


class NeedResponse(BaseModel):
    name: str
    description: str


class Sector(BaseModel):
    name: str
    description: str


class Company:
    def __init__(self, name: str, description: str, sector: Sector):
        self.name = name
        self.description = description
        self.sector = sector
        self.products = []
        self.needs = []

    def add_product(self, product: ProductReponse):
        self.products.append(product)

    def add_need(self, need: NeedResponse):
        self.needs.append(need)
