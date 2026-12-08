import os
import uvicorn
from salesforce_agent.config import settings


if __name__ == "__main__":
    print("Google API key loaded:", bool(settings.google_api_key))
    print("Gemini model:", settings.gemini_model)
    print("Salesforce mock mode:", settings.salesforce_mock_mode)
    uvicorn.run("salesforce_agent.api:app", host="127.0.0.1", port=8000, reload=True)
