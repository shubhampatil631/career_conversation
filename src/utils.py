import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)

google_api_key = os.getenv('GOOGLE_API_KEY')
