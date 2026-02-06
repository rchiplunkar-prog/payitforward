from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

app = FastAPI()

# A simple data model for our POST request
class Item(BaseModel):
    name: str
    description: Optional[str] = None
    price: float

# 1. GET Endpoint
@app.get("/")
def read_root():
    return {"message": "Welcome to the uv-powered REST server!"}

@app.get("/items/{item_id}")
def read_item(item_id: int):
    return {"item_id": item_id, "status": "Found"}

# 2. POST Endpoint
@app.post("/items/")
def create_item(item: Item):
    return {
        "message": "Item created successfully!",
        "item_name": item.name,
        "total_price": item.price * 1.05  # Adding a fake 5% tax
    }   


if __name__ == "__main__":
    main()
