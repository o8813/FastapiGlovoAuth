from .views import *
from fastapi import FastAPI
from sqladmin import Admin
from database.connection import async_engine

def admin_setup(app: FastAPI):
    admin = Admin(app=app, engine=async_engine)
    admin.add_view(UserAdmin)
    admin.add_view(UserRefreshAdmin)