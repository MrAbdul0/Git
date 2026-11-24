class Employee:
    def __init__(self, sender, receiver, subject, body):
        self.sender = sender
        self.receiver = receiver
        self.subject = subject
        self.body = body

    def mark_as_read(self):
        self.read = True

    def display_full_email(self):
        self.mark_as_read()
        print(f"\n{' Email ': -^29}")
        print(f"{'From:':<10}{self.sender.name}")
        print(f"{'To:':<10}{self.revceiver.name}")
        print(f"{'Subject:':<10}{self.subject}")
        print(f"{'Received:':<10}{self.timestamp.strftime('%Y-%m-%d %H:%M')}")
        print(f"{'Body:':<10}{self.body}")
        print(f"{'':-^29}\n")

    def __str__(self):
        return  f" From: {self.sender.name:<10} | Subject: {self.subject[:15]:<15} | Time: {self.timestamp.strftime('%Y-%m-%d %H:%M')}"

email = Employee('Abdull', 'Sani', 'Nelfund Update', 'I just wanted to update you about the next action to take')
print(str(email))
       