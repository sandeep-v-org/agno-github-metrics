from agno.agent import Agent
from agno.models.openai import OpenAIChat   # swap for Groq/Anthropic if you prefer
from dotenv import load_dotenv
import os
print("OpenAI key:", os.getenv("OPENAI_API_KEY"))
load_dotenv()
agent = Agent(
    name="HelloAgent",
    role="You are a concise, helpful assistant.",
    model=OpenAIChat(id="gpt-5-nano"),     # pick any supported model id
    markdown=True,
)

if __name__ == "__main__":
    print(agent.run("Hi, How are you?").content)