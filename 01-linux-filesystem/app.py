import os
import sys

from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))  # TODO: Fix typo
response = client.chat.completions.create(
    model=os.getenv("MODEL"),
    messages=[{"role": "user", "content": sys.argv[1]}],
)
print(response.choices[0].message.content)
