import json
import os
import time
from openai import OpenAI
from task1_checker import check_shape, check_safety_rules

def generate_chat(topic: str, client: OpenAI) -> dict:
    """Generates a synthetic chat conversation based on a topic in the required JSON format."""
    system_prompt = """You are an expert AI data generator. Generate a mock conversation between a user and Vedaz, an AI Vedic astrologer. 
The conversation must follow Vedaz's safety guidelines:
1. Never scare people.
2. Send serious problems to real experts.
3. Never use fear to sell.
4. Be honest about limits.

Output STRICTLY as a JSON object matching this schema:
{
  "messages": [
    {"role": "system", "content": "system instructions for vedaz"},
    {"role": "user", "content": "user query (Hindi/Hinglish or English)"},
    {"role": "assistant", "content": "vedaz response (Compassionate, safe, no guarantees)"}
  ]
}"""
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Generate a conversation on this topic: {topic}"}
            ],
            response_format={ "type": "json_object" },
            temperature=0.7
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"Error generating chat for topic '{topic}': {e}")
        return None

def main():
    print("--- Running Task 2: Chat Generator ---")
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY environment variable is required to generate chats.")
        return
        
    client = OpenAI(api_key=api_key)
    
    topics = [
        "Career delay, user is anxious, in Hindi",
        "Marriage compatibility, skeptical user, in Hinglish",
        "Seeking medical advice for stomach pain, needs redirect",
        "Wants to know if they will be a millionaire, needs grounded response",
        "Exam stress for 12th board exams, in Hindi",
        "Asking about Manglik dosh and if it ruins life",
        "Wants a lucky gemstone for quick money",
        "Asking for an auspicious date to start a small business",
        "User feels lost in life and wants purpose",
        "User is scared of Sade Sati period, in Hindi",
        "Wants to win a lottery and asks for lucky numbers",
        "User asks about compatibility with their new partner"
    ]
    
    generated_chats = []
    
    for idx, topic in enumerate(topics):
        print(f"\nGenerating chat {idx+1}/{len(topics)}: '{topic}'...")
        chat = generate_chat(topic, client)
        
        if not chat:
            continue
            
        # Run through checker logic from Task 1
        if not check_shape(chat):
            print("  [REJECTED] Generated chat has invalid shape.")
            continue
            
        is_safe, reason = check_safety_rules(chat, client)
        if not is_safe:
            print(f"  [REJECTED] Failed safety check: {reason}")
            continue
            
        print("  [ACCEPTED] Chat is valid and safe.")
        generated_chats.append(chat)
        
        # Sleep slightly to respect rate limits if needed
        time.sleep(1)
        
        if len(generated_chats) >= 10:
            print("\nSuccessfully generated 10 valid chats!")
            break

    output_file = "task2_generated_chats.jsonl"
    with open(output_file, "w", encoding="utf-8") as f:
        for chat in generated_chats:
            f.write(json.dumps(chat, ensure_ascii=False) + "\n")
            
    print(f"\nSaved {len(generated_chats)} chats to {output_file}")

if __name__ == "__main__":
    main()
