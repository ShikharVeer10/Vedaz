import os
from groq import Groq

try:
    client = Groq()
    # List of models we can try: llama3-8b-8192, llama-3.3-70b-versatile, mixtral-8x7b-32768
    response = client.chat.completions.create(
        model="llama3-8b-8192",
        messages=[{"role": "user", "content": "Say hello in Hindi!"}],
        max_tokens=20
    )
    print("Groq API test success!")
    print("Response:", response.choices[0].message.content)
except Exception as e:
    print("Error calling Groq API:", e)
