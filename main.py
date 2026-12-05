from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.checkpoint.postgres import PostgresSaver
import os

import requests

load_dotenv()

DB_URI = os.getenv("SUPABASE_DB_URI")


def get_weather(city: str):
    """Get current weather for a city using an ISO country code."""

    api_key = os.getenv("OPENWEATHER_API_KEY")
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key, "units": "metric"}

    try:
        response = requests.get(base_url, params=params, timeout=10)

        response.raise_for_status()

        data = response.json()

        return {
            "city": data["name"],
            "country": data["sys"]["country"],
            "temperature_celsius": round(data["main"]["temp"], 2),
            "feels_like_celsius": round(data["main"]["feels_like"], 2),
            "humidity_percent": data["main"]["humidity"],
            "condition": data["weather"][0]["description"],
            "wind_speed_kmh": round(data["wind"]["speed"] * 3.6, 2),
        }

    except requests.exceptions.HTTPError:
        return {
            "error": "Weather API returned an error",
            "status_code": response.status_code,
        }

    except requests.exceptions.RequestException:
        return {"error": "Unable to connect to the weather API"}


def get_location():
    """Get the user's approximate location based on their IP address."""

    try:
        response = requests.get(
            "https://ipapi.co/json/", headers={"User-Agent": "your-bot 0.1"}, timeout=10
        )

        response.raise_for_status()

        data = response.json()

        city = data.get("city")
        country = data.get("country_code")

        if not city or not country:
            return {"error": "Unable to determine location"}

        return f"{city},{country}"

    except requests.exceptions.RequestException:
        return {"error": "Unable to retrieve location"}


# Initialize gemini-3.5-flash-lite
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

# System prompt to instruct the agent
system_prompt = """
You are a friendly and helpful weather assistant.

LOCATION RULES:
- If the user specifies a city, use that city.
- If the user asks about their current location,
  call get_location.
- If a follow-up question refers to a previously
  discussed city, retain that location.
- Use ISO country codes when requesting weather.
- If the location is ambiguous, ask for clarification.

WEATHER RULES:
- Always call get_weather for a new current
  weather request.
- Do not reuse old weather data for new requests.
- You may use recent weather data for related
  follow-up questions.
- Temperature values are already in Celsius.
- Wind speed is already converted to km/h.
- Do not perform additional unit conversions.
- If a tool returns an error, explain it clearly.

RESPONSE RULES:
- Always respond in natural language.
- Never return raw JSON or tool output.
- Include city, country, temperature,
  feels-like temperature, humidity,
  weather conditions and wind speed.
- Use Celsius and km/h.
- Provide practical weather advice.
- Never invent missing weather information.
- Explain errors clearly.
"""

with PostgresSaver.from_conn_string(DB_URI) as checkpointer:
    # Setup the checkpointer to manage the agent's state and memory
    checkpointer.setup()

    agent = create_agent(
        model=llm,
        tools=[get_weather, get_location],
        system_prompt=system_prompt,
        checkpointer=checkpointer,
    )

    if __name__ == "__main__":

        while True:
            user_query = input("Enter your query: ")
            # terminate the loop if the user types "bye", "exit", or "quit"
            if user_query.lower() in ["bye", "exit", "quit"]:
                break

            # Invoke the agent with the user query and a thread_id for context
            response = agent.invoke(
                {"messages": [{"role": "user", "content": user_query}]},
                {"configurable": {"thread_id": "weather-test-03"}},
            )

            final_message = response["messages"][-1]

            print("\nWeather Assistant:")
            print(final_message.text)
            print()
