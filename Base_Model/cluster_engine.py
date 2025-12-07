from server import Server
from weibull_model import generate_residual_ttf

SIM_DURATION = 8760.0  # godziny (1 rok)


class Base_Model_Engine:

    def __init__(self, servers=None):
        self.current_time = 0.0

        if servers is not None:
            self.servers = servers
        else:
            self.servers = [Server(i) for i in range(1, 4)]

        self.state_durations = {'S3': 0.0, 'S2': 0.0, 'S1': 0.0, 'S0': 0.0}
        self.num_failures = 0

        self.total_repair_time = 0.0
        self.repair_count = 0
        self.failure_timestamps = []

    def get_cluster_state(self) -> str:
        num_available = sum(1 for s in self.servers if s.state != "DOWN")
        if num_available == 3: return 'S3'
        if num_available == 2: return 'S2'
        if num_available == 1: return 'S1'
        return 'S0'

    def update_state_duration(self, state: str, duration: float):
        if duration > 0:
            self.state_durations[state] += duration

    def run_simulation(self):
        current_cluster_state = self.get_cluster_state()

        while self.current_time < SIM_DURATION:

            next_event_time = SIM_DURATION - self.current_time
            event_type = None
            responsible_server = None

            for s in self.servers:
                # Awaria
                if s.state == "UP" and 0 < s.ttf_remaining < next_event_time:
                    next_event_time = s.ttf_remaining
                    event_type = "FAILURE"
                    responsible_server = s
                # Koniec naprawy
                elif s.state == "DOWN" and 0 < s.ttr_duration < next_event_time:
                    next_event_time = s.ttr_duration
                    event_type = "REPAIR_END"
                    responsible_server = s

            if self.current_time + next_event_time >= SIM_DURATION:
                self.update_state_duration(current_cluster_state,
                                           SIM_DURATION - self.current_time)
                self.current_time = SIM_DURATION
                break

            self.update_state_duration(current_cluster_state, next_event_time)
            self.current_time += next_event_time

            # Aktualizacja stanów i WIEKU
            for s in self.servers:
                if s.state == "UP":
                    s.age += next_event_time
                    s.ttf_remaining = max(0.0, s.ttf_remaining - next_event_time)
                elif s.state == "DOWN":
                    s.ttr_duration = max(0.0, s.ttr_duration - next_event_time)

            if event_type == "FAILURE":
                responsible_server.fail()
                responsible_server.fail_time = self.current_time
                self.num_failures += 1
                self.failure_timestamps.append(self.current_time)

            elif event_type == "REPAIR_END":
                repair_duration = self.current_time - responsible_server.fail_time
                self.total_repair_time += repair_duration
                self.repair_count += 1
                responsible_server.fail_time = None

                # Uwaga: naprawa NIE odmładza serwera.
                responsible_server.state = "UP"
                responsible_server.ttr_duration = 0.0
                # Resztkowy TTF zależny od wieku:
                responsible_server.ttf_remaining = generate_residual_ttf(responsible_server.age)

            current_cluster_state = self.get_cluster_state()

    def get_results(self):
        availability = 1.0 - (self.state_durations['S1'] +
                              self.state_durations['S0']) / SIM_DURATION
        return {
            "availability": availability,
            "failures": self.num_failures,
            "repairs": self.repair_count,
            "state_durations": self.state_durations
        }
