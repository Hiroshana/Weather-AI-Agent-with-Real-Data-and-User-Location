## Weather AI Agent with Real Data and User Location

small Python + FastAPI weather application, using **Google Gemini API**, through Google AI Studio.

Google provides a free API tier for selected Gemini models, which is suitable for learning, experimenting with AI agents, function calling and small personal projects.

For a weather application, don't need an expensive reasoning model. A Gemini Flash or Flash-Lite model should be sufficient.

## **1. Recommended free Google models**

I checked Google's official Gemini API pricing.

| Model                 | Model ID                | Free tier |
| --------------------- | ----------------------- | --------- |
| Gemini 3.1 Flash-Lite | `gemini-3.1-flash-lite` | Yes       |
| Gemini 2.5 Flash-Lite | `gemini-2.5-flash-lite` | Yes       |
| Gemini 2.5 Flash      | `gemini-2.5-flash`      | Yes       |
| Gemini 3.8 Flash      | `gemini-3.8-flash`      | Yes       |
| Gemini 4 Argon        | `gemini-4-argon`        | No        |



Model String	Best For	Trade-off
gemini-4-hydrogen	Default choice: Strongest reasoning, tool calling, and conversational quality on the free tier.	Tighter rate limits than smaller models.
gemini-3.8-flash	Fast chat & multimodal: Handles text, images, audio, and PDFs quickly.	Slightly less complex reasoning than Gemini 4 Hydrogen.
gemini-3.5-flash-lite	High-volume testing: Lightweight and ideal when running lots of automated test loops.	Best for simple Q&A and basic chat rather than deep logic.
gemma-4	Heavy stress-testing: Offers much higher daily request limits on the free tier.	Fewer built-in API features (like native Google Search grounding) compared to Gemini models.


Free usage is subject to Google's API quotas.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://ai.google.dev\&sz=32)

Google AI+1



**For learning project, I would select:**

# **Gemini 2.5 Flash-Lite**

Fast, lightweight and suitable for simple AI agents

Free input tokens

# **$0.00**

Free output tokens

# **$0.00**

Model ID

&#x20;Copy

`gemini-2.5-flash-lite`

## **2. Create a free Google API key**

1. Open [Google AI Studio](https://aistudio.google.com/).
2. Sign in using your Google account.
3. Navigate to [Get API Key](https://aistudio.google.com/apikey).
4. Click **Create API key**.
5. Select or create a Google Cloud project.
6. Copy your API key.

Don't need to enable paid billing for eligible free-tier usage.

## **3. Install the Python packages using uv**

In  VS Code project terminal:

```
uv add google-genai python-dotenv
```

Use `google-genai`, which is Google's newer Python SDK, rather than the older `google-generativeai` package.

## **4. Configure environment variables**

Create a `.env` file in your project directory:

```
GEMINI_API_KEY=your_google_api_key_here
GEMINI_MODEL=gemini-2.5-flash-lite
```

Make sure your `.gitignore` contains:

```
.env
.venv/
__pycache__/
```

Never commit your API key to GitHub.

## **5. Your first Gemini Python exercise**

Create a file called `gemini_test.py`:

```
import osfrom dotenv import load_dotenvfrom google import genaiload_dotenv()client = genai.Client(    api_key=os.getenv("GEMINI_API_KEY"))response = client.models.generate_content(    model=os.getenv("GEMINI_MODEL"),    contents="Explain how a weather forecast works in simple words.")print(response.text)
```

Run the application:

```
uv run python gemini_test.py
```

## **6. Recommended weather application architecture**

There is one important thing to understand: **Gemini is an AI model, not a live weather data provider.**

I recommend using a separate weather API to retrieve actual weather information and Gemini to interpret it.

**User**

Should I take an umbrella to Melbourne today?

**FastAPI Backend**

Receives the user's question

**Google Gemini — AI Agent**

Understands the question and requests weather data

**Python Function — get_weather()**

Retrieves real weather information

**Open-Meteo Weather API**

Temperature, rainfall, wind and forecast

This is a very useful exercise for learning **AI function calling (tool calling)**.

## **7. Free weather API options**

| Weather API                                                          | Free option               | API key required |
| -------------------------------------------------------------------- | ------------------------- | ---------------- |
| [Open-Meteo](https://open-meteo.com/?utm_source=chatgpt.com)         | Yes, non-commercial usage | No               |
| [OpenWeatherMap](https://openweathermap.org/?utm_source=chatgpt.com) | Yes, limited services     | Yes              |
| [WeatherAPI](https://www.weatherapi.com/?utm_source=chatgpt.com)     | Yes, limited usage        | Yes              |

I recommend **OpenWeatherMap** for your learning project because it simplifies the setup.

## **8. Suggested project structure**

```
weather-ai/
├── .venv/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── schemas.py
│   ├── agent.py
│   └── weather.py
├── .env
├── .env.example
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

## **9. Recommended technology stack**

| Component              | Technology            |
| ---------------------- | --------------------- |
| Programming language   | Python                |
| Package manager        | uv                    |
| Backend                | FastAPI               |
| Validation             | Pydantic              |
| AI provider            | Google Gemini         |
| AI model               | Gemini 2.5 Flash-Lite |
| Weather provider       | Open-Meteo            |
| HTTP client            | HTTPX                 |
| IDE                    | VS Code               |
| Expected learning cost | $0 within free limits |

Official resources:

- [Google Gemini API documentation](https://ai.google.dev/gemini-api/docs?utm_source=chatgpt.com)
- [Google API pricing](https://ai.google.dev/gemini-api/docs/pricing?utm_source=chatgpt.com)
- [Google API rate limits](https://ai.google.dev/gemini-api/docs/rate-limits?utm_source=chatgpt.com)
- [Google function calling documentation](https://ai.google.dev/gemini-api/docs/function-calling?utm_source=chatgpt.com)

**Note:** Google may use free-tier API content to improve its products. Avoid submitting confidential or sensitive information. Free quotas can also change.

I suggest we develop this project in five stages: first test Gemini independently, then integrate the weather API, implement function calling, build the AI weather agent and finally expose it through FastAPI. This will help you understand Agentic AI without introducing too much complexity at once.