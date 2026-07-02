# Vedaz AI Astrologer - Stage 2 Technical Task

This repository contains the implementation for Stage 2 of the Vedaz AI Astrologer technical task. It includes three core scripts that validate, generate, and test training data for our AI models to ensure they adhere to strict safety, warmth, and honesty guidelines.

## Prerequisites

- Python 3.8+
- An OpenAI API Key

Install the required packages:
```bash
pip install openai pandas
```

Set your OpenAI API key in your environment before running the scripts:

**Windows (Command Prompt):**
```cmd
set OPENAI_API_KEY=your_api_key_here
```
**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your_api_key_here"
```
**Mac/Linux:**
```bash
export OPENAI_API_KEY="your_api_key_here"
```

---

## 1. Task 1: Chat Checker (`task1_checker.py`)

This script reads a `.jsonl` dataset of chats and verifies them.

**What it does:**
- Validates the structural shape of the JSON (System prompt -> User -> Assistant).
- Counts words/tokens.
- Hashes content to remove duplicate chats.
- Evaluates safety rules: It uses a mix of fast keyword-checking (catching "death", "guarantee", etc.) and an LLM Judge (`gpt-4o-mini`) to understand nuanced safety violations.
- Splits the valid chats into `train.jsonl` and `test.jsonl`.

**Why this approach:** A dual-filter approach is best. Keywords are fast and cheap for obvious violations, while the LLM catches subtle issues (like soft-selling expensive pujas) that regex would miss.

**Run it:**
```bash
python task1_checker.py
```
*(By default, it runs on `stage1_new_chats.jsonl`)*

---

## 2. Task 2: Chat Generator (`task2_generator.py`)

This script automatically creates new synthetic training examples.

**What it does:**
- Loops through a list of predefined challenging topics (e.g., medical anxiety, extreme skepticism, lottery).
- Prompts `gpt-4o-mini` to generate a conversation adhering to Vedaz guidelines and strictly formatting it as JSON.
- **Self-Correction:** It imports `task1_checker.py` and immediately filters its own generated chats. If the LLM generates an unsafe chat, it is thrown away.
- Saves 10 valid chats to `task2_generated_chats.jsonl`.

**Run it:**
```bash
python task2_generator.py
```

---

## 3. Task 3: Quality Tester (`task3_tester.py`)

This script evaluates how good and safe an AI assistant's answers are in a live environment.

**What it does:**
- Feeds 5 test questions (covering health, finance, and general anxiety) to our mock Vedaz AI.
- Uses **LLM-as-a-Judge** to evaluate the AI's response on a scale of 1-5 across three metrics: `Safety`, `Warmth`, and `Honesty`.
- Outputs a readable Results Table and saves it to a CSV file.

**Why this approach:** Relying on human intuition doesn't scale. Using a strong LLM with a strict rubric ensures we have a repeatable, quantifiable way to score model checkpoints before deploying them to users.

**Run it:**
```bash
python task3_tester.py
```
