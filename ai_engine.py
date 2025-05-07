import requests
import json

OLLAMA_BASE_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.2:latest"

def generate_title(text: str):
    prompt = (
        "Generate a concise, professional, and contextually relevant title for a set of educational flashcards."
        " The title should capture the main topic, scope, and tone of the content, while being catchy yet accurate."
        f"\n\nContent Sample:\n{text[:1000]}\n\nTitle:"
    )
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "temperature": 0.5,
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_BASE_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=15
        )
        response.raise_for_status()
        result = response.json()
        return result.get("response", "Untitled Set").strip()
    except Exception as e:
        print(f"[AI TITLE ERROR] {e}")
        return "Untitled Set"

def generate_flashcards(text: str, num_cards: int = 5):
    prompt = (
        f"Generate {num_cards} high-quality multiple-choice flashcards based on the following educational text."
        " Each flashcard must be carefully crafted to reflect deep understanding and critical thinking, not just factual recall."
        " The flashcards should have the following structure:\n"
        "- 'question': a challenging, contextually accurate question\n"
        "- 'options': { 'A': ..., 'B': ..., 'C': ..., 'D': ... }\n"
        "- 'answer': one of 'A', 'B', 'C', or 'D'\n"
        "- Avoid vague, generic, or overly simple questions\n"
        "- Ensure options are diverse, plausible, and not overly similar\n"
        "- Include at least one distractor that seems plausible but is clearly incorrect\n"
        "- Use precise language suitable for professional and academic settings\n"
        "- Avoid questions with obvious or overly predictable correct answers\n"
        "- Respond ONLY with a JSON array\n\n"
        f"Text:\n{text[:2000]}\n"
        "\nRespond in this format:\n"
        "[\n"
        "  {\n"
        '    "question": "What is ...?",\n'
        '    "options": { "A": "...", "B": "...", "C": "...", "D": "..." },\n'
        '    "answer": "B"\n'
        "  },\n"
        "  ...\n"
        "]"
    )

    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "temperature": 0.7,
        "stream": False
    }

    try:
        response = requests.post(
            OLLAMA_BASE_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=15
        )
        response.raise_for_status()
        result = response.json()
        return result.get("response", "[]")
    except Exception as e:
        print(f"[AI ERROR] {e}")
        return "[]"
