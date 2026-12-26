from dataclasses import dataclass


@dataclass
class ConversationMemory:
    messages: list[dict]
    max_messages: int = 10

    def add_user_message(self, content: str) -> None:
        self.messages.append(
            {
                "role": "user",
                "content": content,
            }
        )
        self._trim()

    def add_assistant_message(self, content: str) -> None:
        self.messages.append(
            {
                "role": "assistant",
                "content": content,
            }
        )
        self._trim()

    def _trim(self) -> None:
        if len(self.messages) > self.max_messages:
            self.messages = self.messages[-self.max_messages :]

    def as_prompt(self) -> str:
        if not self.messages:
            return ""

        return "\n".join(
            f"{message['role'].upper()}: {message['content']}"
            for message in self.messages
        )