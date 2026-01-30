import os
from dotenv import load_dotenv
from agents import AsyncOpenAI, OpenAIChatCompletionsModel
from agents.run import RunConfig


load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")


# Use OpenAI API
openai_client = AsyncOpenAI(
    api_key=openai_api_key,
)


# Use GPT-4o-mini for good performance and cost efficiency
model = OpenAIChatCompletionsModel(
    model="gpt-4o-mini",
    openai_client=openai_client,
)

config = RunConfig(
    model=model,
    model_provider=openai_client,
)