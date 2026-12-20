from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import tool
_ = load_dotenv()
model = ChatGroq(
    model="openai/gpt-oss-20b",temperature=0.2, api_key=os.environ.get("OPENAI_API_KEY"))

@tool
def add(a, b) -> int:
    """Add two numbers together."""
    print(f"TOOL CALLED: add(a={a}, b={b})")
    return a+b

agent = create_agent(model=model, tools=[add])

def run_agent():
    while True:
      input_text = input("Enter your query: ")
      if input_text.lower() == "exit":
       break
      result=  agent.invoke({"messages": [("human", input_text)]})
      print(result['messages'][-1].content)
    

run_agent()
    
    