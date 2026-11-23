import json
import urllib.request
from config import SYSTEM_PROMPT

class StarcoreBrain:
    def __init__(self, memory):
        self.memory = memory
        self.url = "http://127.0.0.1:8080/v1/chat/completions"

    def reply(self, user_text: str) -> str:
        try:
            history = self.memory.recent(6)

            messages = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT +
                    "\nYou are STARCORE, this user's personal AI research assistant. "
                    "Never invent facts about STARCORE. Be concise and helpful."
                }
            ]

            for item in history:
                if item.get("role") in ("user", "assistant"):
                    messages.append({
                        "role": item["role"],
                        "content": item["content"]
                    })

            messages.append({
                "role": "user",
                "content": user_text
            })

            payload = {
                "model": "local-model",
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 512,
                "chat_template_kwargs": {
                    "enable_thinking": False
                }
            }

            request = urllib.request.Request(
                self.url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )

            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read().decode("utf-8"))

            answer = result["choices"][0]["message"]["content"].strip()

            if not answer:
                return "STARCORE: Empty response from model."

            self.memory.add("user", user_text)
            self.memory.add("assistant", answer)

            return answer

        except Exception as error:
            return f"STARCORE ERROR: {error}"
