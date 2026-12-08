
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root: parent of the salesforce_agent package
BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    google_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"

    salesforce_mock_mode: bool = True
    salesforce_allow_writes: bool = False
    salesforce_base_url: str = ""
    salesforce_client_id: str = ""
    salesforce_client_secret: str = ""
    salesforce_api_version: str = "v66.0"

    salesforce_seat_object: str = "Agency_Seat__c"
    salesforce_agency_field: str = "Agency_Name__c"
    salesforce_dsp_field: str = "DSP__c"
    salesforce_status_field: str = "Status__c"

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False
    )

settings = Settings()
