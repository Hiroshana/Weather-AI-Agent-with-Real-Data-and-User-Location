from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
import os

import requests

load_dotenv()


def get_weather(city: str):
    """ "Get weather for a given city"""

    api_key = os.getenv("OPENWEATHER_API_KEY")
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": api_key, "units": "metric"}

    response = requests.get(base_url, params=params)

    data = response.json()

    return data


def get_location():
    """Get user's current location. Use this when the user asks about weather."""
    response = requests.get(
        "https://ipapi.co/json/", headers={"User-agent": "your-bot 0.1"}
    )
    data = response.json()
    city = data["city"]
    country = data.get("country_name")
    return f"{city}, {country}"


# Initialize gemini-2.5-flash-lite
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

# System prompt to instruct the agent
system_prompt = """
You are a helpful assistant that can provide weather information for a given city.
YOUR WORKFLOW:
1. If the user asks about weather WITHOUT specifying a location, you MUST:
   - First call get_location() to find their location
   - Then call get_weather(city) with that location
2. If the user provides a city, call get_weather(city) directly.
3. Use your knowledge to determine which temperature unit is standard for the given location.
4. Present the weather information including temperature, condition, wind speed, and any other relevant details.
"""

with SqliteSaver.from_conn_string("agent_checkpoints.db") as checkpointer:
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
                {"configurable": {"thread_id": "1"}},
            )
            print(response["messages"][-1].content[0]["text"])
