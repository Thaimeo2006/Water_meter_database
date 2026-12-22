from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy import or_, and_, case
from sqlalchemy.orm import Session
from database import Customer
from ultis import check_user, get_db

router = APIRouter(
    prefix="/customer",
    tags=["API for customer"]
)