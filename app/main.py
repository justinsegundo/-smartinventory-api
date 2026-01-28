from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import timedelta
import openai
import os
import pandas as pd
import io
from dotenv import load_dotenv

from app.database import engine, get_db, Base
from app import models, schemas, crud
from app.auth import (
    verify_password, 
    create_access_token, 
    get_current_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

load_dotenv()

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SmartInventory API",
    description="AI-Powered Product Management System",
    version="1.0.0"
)

openai.api_key = os.getenv("OPENAI_API_KEY")

@app.get("/")
def read_root():
    return {
        "message": "Welcome to SmartInventory API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.post("/register", response_model=schemas.UserResponse)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    return crud.create_user(db=db, user=user)

@app.post("/token", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_username(db, username=form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/categories", response_model=schemas.CategoryResponse)
def create_category(
    category: schemas.CategoryCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.create_category(db=db, category=category)

@app.get("/categories", response_model=List[schemas.CategoryResponse])
def list_categories(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return crud.get_categories(db, skip=skip, limit=limit)

@app.get("/categories/{category_id}", response_model=schemas.CategoryResponse)
def get_category(category_id: int, db: Session = Depends(get_db)):
    category = crud.get_category(db, category_id=category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@app.post("/suppliers", response_model=schemas.SupplierResponse)
def create_supplier(
    supplier: schemas.SupplierCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.create_supplier(db=db, supplier=supplier)

@app.get("/suppliers", response_model=List[schemas.SupplierResponse])
def list_suppliers(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return crud.get_suppliers(db, skip=skip, limit=limit)

@app.get("/suppliers/{supplier_id}", response_model=schemas.SupplierResponse)
def get_supplier(supplier_id: int, db: Session = Depends(get_db)):
    supplier = crud.get_supplier(db, supplier_id=supplier_id)
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    return supplier

@app.post("/products", response_model=schemas.ProductResponse)
def create_product(
    product: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    existing = crud.get_product_by_sku(db, sku=product.sku)
    if existing:
        raise HTTPException(status_code=400, detail="SKU already exists")
    return crud.create_product(db=db, product=product)

@app.get("/products", response_model=List[schemas.ProductResponse])
def list_products(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return crud.get_products(db, skip=skip, limit=limit, search=search)

@app.get("/products/{product_id}", response_model=schemas.ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = crud.get_product(db, product_id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.put("/products/{product_id}", response_model=schemas.ProductResponse)
def update_product(
    product_id: int,
    product: schemas.ProductUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    updated = crud.update_product(db, product_id=product_id, product=product)
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated

@app.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    success = crud.delete_product(db, product_id=product_id)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}

@app.get("/products/alerts/low-stock", response_model=List[schemas.ProductResponse])
def get_low_stock_alerts(
    threshold: int = 10,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    return crud.get_low_stock_products(db, threshold=threshold)

@app.post("/ai/generate-description")
def generate_description(
    request: schemas.AIGenerateRequest,
    current_user: models.User = Depends(get_current_user)
):
    try:
        prompt = f"Write a compelling product description for: {request.product_name}"
        if request.category:
            prompt += f" in the {request.category} category"
        prompt += ". Keep it concise, highlight key features and benefits. Maximum 100 words."
        
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a product description writer for e-commerce."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200,
            temperature=0.7
        )
        
        description = response.choices[0].message.content.strip()
        return {"product_name": request.product_name, "description": description}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")

@app.post("/products/bulk-import", response_model=schemas.BulkImportResponse)
async def bulk_import_products(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    
    contents = await file.read()
    df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
    
    required_columns = ['name', 'sku', 'price', 'quantity']
    if not all(col in df.columns for col in required_columns):
        raise HTTPException(status_code=400, detail=f"CSV must contain columns: {required_columns}")
    
    total = len(df)
    success = 0
    failed = 0
    errors = []
    
    for index, row in df.iterrows():
        try:
            existing = crud.get_product_by_sku(db, sku=str(row['sku']))
            if existing:
                errors.append(f"Row {index + 1}: SKU {row['sku']} already exists")
                failed += 1
                continue
            
            product_data = schemas.ProductCreate(
                name=str(row['name']),
                sku=str(row['sku']),
                price=float(row['price']),
                quantity=int(row['quantity']),
                description=str(row.get('description', '')),
                cost=float(row['cost']) if 'cost' in row and pd.notna(row['cost']) else None,
                category_id=int(row['category_id']) if 'category_id' in row and pd.notna(row['category_id']) else None,
                supplier_id=int(row['supplier_id']) if 'supplier_id' in row and pd.notna(row['supplier_id']) else None
            )
            crud.create_product(db=db, product=product_data)
            success += 1
        except Exception as e:
            errors.append(f"Row {index + 1}: {str(e)}")
            failed += 1
    
    return {
        "total": total,
        "success": success,
        "failed": failed,
        "errors": errors[:10]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)