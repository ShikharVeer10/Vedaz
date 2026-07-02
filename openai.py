import os
from openai import OpenAI

try:
    client = OpenAI()
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Say hello!"}],
        max_tokens=10
    )
    print("OpenAI API test success!")
    print("Response:", response.choices[0].message.content)
except Exception as e:
    print("Error calling OpenAI API:", e)
