"""Main program, run the server, manage admin page, connect to mobile app"""

from routers import auth, record, history, meter, search, AI_dev, customer
from routers.admin import AdminAuth
from config import JWT_SECRET_KEY
from database import engine
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqladmin import Admin
from admin import UserAdmin, CustomerAdmin, MeterAdmin, MeterRecordAdmin
import hashlib
import os

#Create "images" dir to save image
os.makedirs("./images", exist_ok=True)
#Create "coordinates" dir to save log file from AI model
os.makedirs("./coordinates", exist_ok=True)

app = FastAPI()
app.mount("/images", StaticFiles(directory="images"), name="images")
app.mount("/coordinates", StaticFiles(directory="coordinates"), name="coordinates")

#Admin page initialize
admin_session_secret = hashlib.sha256(JWT_SECRET_KEY + b":admin_session").hexdigest()
admin = Admin(app, engine, authentication_backend=AdminAuth(secret_key=admin_session_secret))

#Menu page for admin initialize
admin.add_view(UserAdmin)
admin.add_view(CustomerAdmin)
admin.add_view(MeterAdmin)
admin.add_view(MeterRecordAdmin)

app.include_router(auth.router)
app.include_router(record.router)
app.include_router(history.router)
app.include_router(meter.router)
app.include_router(search.router)
app.include_router(AI_dev.router)
app.include_router(customer.router)