import datetime

class TrafficLogger:
    def __init__(self, log_file="traffic_violations.log"):
        self.log_file = log_file

    def log_violation(self, plate, violation_type):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] PLATE: {plate} | VIOLATION: {violation_type}\n"
        with open(self.log_file, "a") as f:
            f.write(log_entry)