import os

from dotenv import load_dotenv

# dev: โหลดค่าจากไฟล์ .env  /  prod: ไม่มีไฟล์ ก็ข้ามไป ไม่ error
load_dotenv()


class Settings:
    APP_NAME: str = os.getenv("APP_NAME", "hello-api")
    GREETING: str = os.getenv("GREETING", "Hello")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
