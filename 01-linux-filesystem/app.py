import os
import sys

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()

llm = ChatOpenAI(model=os.getenv("MODEL"))
response = llm.invoke(sys.argv[1])
print(response.content)
