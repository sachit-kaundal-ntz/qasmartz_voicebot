from pydantic_settings import BaseSettings
from pydantic import EmailStr
from dotenv import load_dotenv
 
load_dotenv(override=True)
 
class Settings(BaseSettings):
    VAPI_PRIVATE_TOKEN: str
    PHONENUMBER_ID: str
    EMAIL_HOST: str
    EMAIL_PORT: str
    EMAIL_USERNAME: str
    EMAIL_PASSWORD: str
    EMAIL_USE_TLS :  str
    EMAIL_FROM : str
    EMAIL_SSL : str
    # EMAIL_TO : str
    VAPI_AGENT_ID : str
    # TWILIO_SID:str
    # TWILIO_AUTH_TOKEN:str
    # TWILIO_FROM_NUMBER:str
    # TWILIO_TO_NUMBER:str
    VAPI_BASE_URL: str
    EMAIL_TO_PRIMARY : EmailStr
    EMAIL_TO_SECONDARY : EmailStr
    OPENAI_API_KEY :str
    GOOGLE_CLIENT_ID :str
    GOOGLE_CLIENT_SECRET:str
    GOOGLE_REFRESH_TOKEN :str
    GOOGLE_CALENDAR_ACCESS_TOKEN :str
    AZURE_TENANT_ID:str
    AZURE_CLIENT_ID:str
    AZURE_CLIENT_SECRET:str
    SENDER_EMAIL:str
    REDIRECT_URI:str
 
    # Scopes for delegated email sending
    SCOPES:str
    MS_GRAPH_ACCESS_TOKEN :str
    class Config:
        env_file = ".env"
       
       
settings = Settings()