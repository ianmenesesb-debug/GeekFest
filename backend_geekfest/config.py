import os
from dotenv import load_dotenv

load_dotenv()


class Config:
  DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"
  SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-prod")

  USE_SQLITE = os.getenv("USE_SQLITE", "False").lower() == "true"

  MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
  MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
  MYSQL_USER = os.getenv("MYSQL_USER", "root")
  MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
  MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "geekfest_db")

  # Link que vai no e-mail de "Esqueci a senha"
  FRONTEND_RESET_URL = os.getenv(
      "FRONTEND_RESET_URL", "http://127.0.0.1:5000/auth/redefinir-senha-pagina"
  )
  RESET_TOKEN_EXP_MINUTES = int(os.getenv("RESET_TOKEN_EXP_MINUTES", "30"))

  MAIL_SERVER = os.getenv("MAIL_SERVER", "smtp.gmail.com")
  MAIL_PORT = int(os.getenv("MAIL_PORT", "587"))
  MAIL_USERNAME = os.getenv("MAIL_USERNAME", "")
  MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "")
  MAIL_SENDER = os.getenv("MAIL_SENDER") or MAIL_USERNAME