import datetime
import os

class logger_class:
    def __init__(self, log_file="logger.txt"):
        self.log_file = log_file
        if not os.path.exists(self.log_file):
            with open(self.log_file, 'w') as f:
                f.write("timestamp,nivel,mensaje\n")

    def log(self, message, level="INFO"):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        message = message.replace(",", ";")
        with open(self.log_file, 'a') as f:
            f.write(f"{timestamp},{level},{message}\n")