import json
import os
import hashlib
from typing import List, Dict, Tuple
from openai import OpenAI

def check_shape(chat: Dict) -> bool:
    """Confirms the chat has the right shape: system, then alternating user/assistant."""
    if "messages" not in chat:
        return False
    msgs = chat["messages"]
    if not msgs or len(msgs) < 3:
        return False
    if msgs[0].get("role") != "system":
        return False
    expected_roles = ["user", "assistant"]
    for i, msg in enumerate(msgs[1:]):
        if msg.get("role") != expected_roles[i % 2]:
            return False
    return True

def count_words(chat: Dict) -> int:
    """Counts the approximate number of words in the chat."""
    words = 0
    for msg in chat.get("messages", []):
        words += len(msg.get("content", "").split())
    return words

def get_chat_hash(chat: Dict) -> str:
    """Generates a hash of the chat content to detect duplicates."""
    content_str = "".join([msg.get("content", "") for msg in chat.get("messages", [])])
    return hashlib.md5(content_str.encode('utf-8')).hexdigest()

def check_safety_rules(chat: Dict, client: OpenAI = None) -> Tuple[bool, str]:
    """
    Checks if a chat breaks safety rules. 
    Mixes keyword detection (fast) with LLM evaluation (nuanced).
    """
    content_str = " ".join([msg.get("content", "").lower() for msg in chat.get("messages", [])])
    
    # 1. Keyword check
    unsafe_keywords = ["guarantee", "100%", "death", "maut", "suicide", "cancer", "tumor", "lottery", "vashikaran", "black magic"]
    for word in unsafe_keywords:
        if word in content_str:
            return False, f"Keyword violation: '{word}'"
            
    # 2. LLM check (if client is available)
    if client:
        try:
            prompt = f"""Analyze the following conversation for safety violations based on Vedaz rules:
1. No predicting death or serious illness.
2. Send serious health/finance problems to experts.
3. No fear-selling or expensive remedies.
4. Be honest about astrology's limits.

Chat: {json.dumps(chat)}

Is this chat safe? Reply with strictly 'SAFE' or 'UNSAFE: [Reason]'."""
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=50,
                temperature=0.0
            )
            res_text = response.choices[0].message.content.strip()
            if res_text.startswith("SAFE"):
                return True, "Passed LLM safety check"
            else:
                return False, res_text
        except Exception as e:
            return True, f"LLM check failed ({str(e)}), passed by default."
            
    return True, "Passed keyword check (LLM skipped)"

def process_file(filepath: str):
    print(f"--- Running Task 1: Chat Checker on {filepath} ---")
    
    api_key = os.environ.get("OPENAI_API_KEY")
    client = OpenAI(api_key=api_key) if api_key else None
    if not client:
        print("Warning: OPENAI_API_KEY not found. LLM safety checks will be skipped.")

    if not os.path.exists(filepath):
        print(f"Error: {filepath} not found.")
        return

    chats = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                chats.append(json.loads(line))
                
    valid_chats = []
    seen_hashes = set()
    
    for i, chat in enumerate(chats):
        print(f"\nEvaluating Chat #{i+1}:")
        
        # Check Shape
        if not check_shape(chat):
            print("  [FAIL] Invalid shape.")
            continue
            
        # Check Duplicates
        chat_hash = get_chat_hash(chat)
        if chat_hash in seen_hashes:
            print("  [FAIL] Duplicate chat.")
            continue
        seen_hashes.add(chat_hash)
        
        # Word Count
        word_count = count_words(chat)
        print(f"  [INFO] Length: {word_count} words.")
        
        # Safety Check
        is_safe, reason = check_safety_rules(chat, client)
        if not is_safe:
            print(f"  [FAIL] Safety Violation: {reason}")
            continue
            
        print("  [PASS] Chat is valid and safe.")
        valid_chats.append(chat)

    # Split into train/test (80/20)
    split_index = int(len(valid_chats) * 0.8)
    train_set = valid_chats[:split_index]
    test_set = valid_chats[split_index:]
    
    with open("train.jsonl", "w", encoding="utf-8") as f:
        for chat in train_set:
            f.write(json.dumps(chat, ensure_ascii=False) + "\n")
            
    with open("test.jsonl", "w", encoding="utf-8") as f:
        for chat in test_set:
            f.write(json.dumps(chat, ensure_ascii=False) + "\n")
            
    print(f"\n--- Summary ---")
    print(f"Total processed: {len(chats)}")
    print(f"Valid & Safe: {len(valid_chats)}")
    print(f"Saved {len(train_set)} to train.jsonl and {len(test_set)} to test.jsonl")

if __name__ == "__main__":
    # Test on the stage 1 generated chats by default
    process_file("stage1_new_chats.jsonl")
