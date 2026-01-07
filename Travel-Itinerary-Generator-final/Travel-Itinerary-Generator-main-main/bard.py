from google import genai
import os
from dotenv import load_dotenv

# Load the environment variables
load_dotenv()
gemini_api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("PALM_API_KEY")

# Initialize client only if API key is available
client = None
if gemini_api_key and gemini_api_key.strip():
    client = genai.Client(api_key=gemini_api_key)
# print(list(palm.list_models()))


# Generate some text.
def generate_itinerary(source, destination, start_date, end_date, no_of_day):
    if not client:
        return "Error: Gemini API key not configured. Please set GEMINI_API_KEY in your .env file."
    
    prompt = f"Generate a personalized trip itinerary for a {no_of_day}-day trip from {source} to {destination} on {start_date} to {end_date}, with an optimum budget (Currency:INR)."
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return(response.text)