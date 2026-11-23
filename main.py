from core.brain import StarcoreBrain
from core.memory import StarcoreMemory
from core.commands import handle_command
from modules.vision import analyze_image
from modules.voice import transcribe_audio, speak_text
from modules.aerospace import simulate_orbit
from config import ASSISTANT_NAME

def main():
    memory = StarcoreMemory()
    brain = StarcoreBrain(memory)
    print(f"\n{ASSISTANT_NAME} — AI SYSTEM ONLINE")
    print("Type /help for commands, /quit to exit.\n")

    while True:
        try:
            message = input("YOU > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSTARCORE > Shutting down.")
            break

        if not message:
            continue
        if message.lower() in {"/quit", "/exit"}:
            print("STARCORE > Goodbye.")
            break

        if message.startswith("/"):
            result = handle_command(message, memory, brain)
            if result:
                print(f"STARCORE > {result}")
            continue

        try:
            answer = brain.reply(message)
            print(f"\nSTARCORE > {answer}\n")
        except Exception as exc:
            print(f"\nSTARCORE ERROR > {exc}\n")

if __name__ == "__main__":
    main()
