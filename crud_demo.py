from fastapi import FastAPI , HTTPException
from typing import Annotated, List, Dict, Optional
from pydantic import BaseModel, Field, field_validator, model_validator, computed_field, EmailStr
import uvicorn

app = FastAPI(title="Product AI API WITH FASTAPI")

class Product(BaseModel):
    name: Annotated[str, Field(max_length= 20, title="name of customer", default="not found")]
    sdt: Annotated[str, Field(max_length=10, pattern=r"^\d+$")]
    email: EmailStr
    quantity: Annotated[int, Field(ge=1, le=6)]
    infoProduct: Dict[str, float]
    customer: Annotated[Optional[List[str]], Field(max_length=6,default=None)]
    
    @field_validator("name")
    @classmethod
    def transform_name(cls, value:str) -> str:
        return value.strip().upper()
    
    @field_validator("email")
    @classmethod
    def email_validation(cls, value:str) -> str:
        domain_email = value.split('@')[-1].lower()
        
        if domain_email != "gmail.com":
            raise ValueError("Email khong hop le!")
        
        return value
    
    @model_validator(mode='after')
    def quantity_product(self):
        if self.quantity != len(self.infoProduct):
            raise ValueError("so luong va sp thuc te khong khop")
        
        return self
    
    @computed_field
    @property
    def total_price(self)->float:
        return round(sum(self.infoProduct.values()),2)

products = {
    1: {
        "name": "Nguyen van hai",
        "sdt": "0971806707",
        "email": "nguyenhai609dev@gmail.com",
        "quantity": 2,
        "infoProduct": {"Iphone": 30.5, "Laptop": 23.6},
        "customer": ["Iphone", "Laptop"],
    },
    2: {
        "name": "Nguyen van B",
        "sdt": "0971806707",
        "email": "nguyenphuong609dev@gmail.com",
        "quantity": 2,
        "infoProduct": {"mouse": 30.5, "keyboard": 23.6},
        "customer": ["mouse", "keyboard"],
    },
}


@app.get("/products/all")
def get_all():
    return {
        "data": products
    }

@app.get("/products/{product_id}")
def get_id(product_id:int):
    if product_id not in products:
        raise HTTPException(status_code=400, detail=f"Product with {product_id} not found")
    
    return {
        "product": products[product_id]
    }
    
@app.post("/products/create/{product_id}")
def create_product(product_id:int, product:Product) :
    if product_id in products:
        raise HTTPException(status_code=400,detail=f"Product with {product_id} already exists!")
    
    products[product_id] = product.model_dump()
    
    return {
        "messages":"Create Product successfuly",
        "data": products
    }

@app.put("/products/update/{product_id}")
def update_product(product_id:int, product:Product):
    if product_id not in products:
        raise HTTPException(status_code= 404, detail="Product not found!")
    
    products[product_id] = product.model_dump()

    return{
        "messages":"Update product successfuly",
        "data": products[product_id]
    }


@app.delete("/products/delete/{product_id}")
def delete_product(product_id:int):
    if product_id not in products:
        raise HTTPException(status_code=404, detail="Product not found!")
    
    delete_product = products.pop(product_id)
    
    return{
        "messages":"delete product successfuly",
        "deleted": delete_product
    }


if __name__ == "__main__":
    uvicorn.run("crud_demo:app", host="127.0.0.1", port=8090, reload=True)