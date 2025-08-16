from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
import json
from app import models, schemas
from app.database import get_db, get_redis

router = APIRouter(prefix="/items", tags=["items"])

@router.post("/", response_model=schemas.Item)
def create_item(item: schemas.ItemCreate, db: Session = Depends(get_db), redis_client = Depends(get_redis)):
    db_item = models.Item(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    
    # Cache the item in Redis
    redis_client.setex(f"item:{db_item.id}", 3600, json.dumps({
        "id": db_item.id,
        "name": db_item.name,
        "description": db_item.description,
        "is_active": db_item.is_active
    }))
    
    return db_item

@router.get("/{item_id}", response_model=schemas.Item)
def read_item(item_id: int, db: Session = Depends(get_db), redis_client = Depends(get_redis)):
    # Try to get from Redis cache first
    cached_item = redis_client.get(f"item:{item_id}")
    if cached_item:
        return json.loads(cached_item)
    
    # If not in cache, get from database
    db_item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Cache the item
    redis_client.setex(f"item:{item_id}", 3600, json.dumps({
        "id": db_item.id,
        "name": db_item.name,
        "description": db_item.description,
        "is_active": db_item.is_active
    }))
    
    return db_item

@router.get("/", response_model=List[schemas.Item])
def read_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    items = db.query(models.Item).offset(skip).limit(limit).all()
    return items