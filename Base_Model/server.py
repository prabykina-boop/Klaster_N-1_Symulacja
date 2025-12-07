from weibull_model import generate_server_ttf
from ttr_model import generate_corrective_ttr

class Server:

    def __init__(self, server_id, initial_state="UP"):
        self.id = server_id
        self.state = initial_state

        self.age = 0.0

        # Czas pozostały do awarii
        self.ttf_remaining = 0.0
        # Czas pozostały do końca naprawy
        self.ttr_duration = 0.0
        # Czas, w którym serwer uległ awarii
        self.fail_time = None

        self.next_pm_due = 0.0
        self.pm_duration = 0.0

        if self.state != "DOWN":
            self.start_life()

    def start_life(self):
        self.age = 0.0

        # Generuje nowy, losowy czas do następnej awarii
        self.ttf_remaining = generate_server_ttf()
        self.state = "UP"
        self.ttr_duration = 0.0

    def fail(self):
        self.state = "DOWN"
        self.ttr_duration = generate_corrective_ttr()
        self.ttf_remaining = 0.0
