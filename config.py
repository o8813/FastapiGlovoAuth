from dotenv import load_dotenv
import os

load_dotenv()
class Config:
    DB_URL = os.getenv('DB_URL')
    SECRET_KEY = os.getenv('SECRET_KEY')
    ALGORITHM = os.getenv('ALGORITHM')

    ACCESS_TOKEN_LIFETIME = 30
    REFRESH_TOKEN_LIFETIME = 7

config = Config()