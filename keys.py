import os

for key in os.environ:
    if "api" in key.lower() or "key" in key.lower() or "secret" in key.lower():
        print(f"{key}: {'*' * len(os.environ[key])}")
