class ConsoleEmailSender:
    def send(self, to: str, subject: str, html: str) -> None:
        print("=== EMAIL ===")
        print("TO:", to)
        print("SUBJECT:", subject)
        print("HTML:", html[:500], "...")
        print("=============")
