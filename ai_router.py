from zoneinfo import ZoneInfo
from google import genai
import os
from dotenv import load_dotenv

from ai_google_calendar import create_event_prompt, list_events_prompt, delete_event_prompt

from utils import messages

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL_NAME = "gemini-2.0-flash"  

TZ = ZoneInfo("Europe/Warsaw")

COMMANDS = ["add_event", "list_events", "remove_event", "clarification_needed"]

schema = {
    "type" : "string",
    "enum": COMMANDS
}

def choose_specified_model(user_prompt: str) -> str:
    """Function which choose a specified ai model using gemini based on user input."""
    

    gemini_instructions = (
        "You act as a command classifier.\n"
        "Convert the user's request (in Polish) into exactly ONE of these strings:\n"
        "add_event, list_events, remove_event.\n"
        "Return ONLY the string, with no punctuation, no explanation, no quotes.\n"
        "If the request is unclear, return: clarification_needed\n"
        "Examples:\n"
        "Dodaj spotkanie na jutro o 15 lubtest jutro 15-16 -> add_event\n"
        "Pokaż mi nadchodzące wydarzenia -> list_events\n"
        "Usuń wydarzenie jutro o 12 -> remove_event\n"
        "Coś o wydarzeniu, ale nie wiem jak -> clarification_needed \n"
    )

    # Dodaj wiadomość użytkownika do historii
    messages.append({"role": "user", "content": user_prompt})

    # Przekaż całą historię do modelu
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=messages,
        config={
            "system_instruction": gemini_instructions,
            "response_mime_type": "text/plain"
        }
    )

    # Dodaj odpowiedź modelu do historii
    messages.append({"role": "assistant", "content": response.text})

    command = response.text.strip()
    if command == "add_event":
        # Zapisz wywołanie narzędzia
        messages.append({
            "role": "tool",
            "tool_call_id": "create_event_api",
            "content": user_prompt
        })
        result = create_event_prompt(user_prompt)
        # Zapisz wynik narzędzia
        messages.append({
            "role": "system",
            "content": f"Wynik funkcji create_event_api: {result}"
        })
    elif command == "list_events":
        messages.append({
            "role": "tool",
            "tool_call_id": "list_events_api",
            "content": user_prompt
        })
        result = list_events_prompt(user_prompt)
        messages.append({
            "role": "system",
            "content": f"Wynik funkcji list_events_api: {result}"
        })
    elif command == "remove_event":
        messages.append({
            "role": "tool",
            "tool_call_id": "delete_event_api",
            "content": user_prompt
        })
        result = delete_event_prompt(user_prompt)
        messages.append({
            "role": "system",
            "content": f"Wynik funkcji delete_event_api: {result}"
        })
    elif command == "clarification_needed":
        print("❓ Doprecyzuj swoje polecenie.")

