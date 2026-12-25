"""Main program, run the server, manage admin page, connect to mobile app"""

from routers import auth, record, history, meter, search, AI_dev, customer
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
import os

#Create "images" dir to save image
os.makedirs("./images", exist_ok=True)
#Create "coordinates" dir to save log file from AI model
os.makedirs("./coordinates", exist_ok=True)

app = FastAPI()
app.mount("/images", StaticFiles(directory="images"), name="images")
app.mount("/coordinates", StaticFiles(directory="coordinates"), name="coordinates")

app.include_router(auth.router)
app.include_router(record.router)
app.include_router(history.router)
app.include_router(meter.router)
app.include_router(search.router)
app.include_router(AI_dev.router)
app.include_router(customer.router)