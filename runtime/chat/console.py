from runtime.agents.agent import Agent


class ConsoleChat:
    def __init__(self, agent: Agent) -> None:
        self.agent = agent

    def run(self) -> None:
        while True:
            message = input("You: ").strip()

            if message.lower() == "exit":
                break
            if message.lower() == "clear":
                self.agent.messages = [self.agent.messages[0]]
                print("История очищена.")
                continue
            if not message:
                continue

            print("AI: ", end="", flush=True)

            for chunk in self.agent.run(message):
                print(chunk, end="", flush=True)

            print("\n")