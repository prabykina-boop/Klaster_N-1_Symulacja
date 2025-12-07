import numpy as np
import copy
from server import Server
from cluster_engine import Base_Model_Engine
from pm_model import PM_Model_Engine

def average_sla(runs=50):
    base_av = []
    pm_av = []

    for _ in range(runs):
        seed = np.random.randint(0, 1_000_000)
        np.random.seed(seed)

        servers = [Server(i) for i in range(1, 4)]

        base_eng = Base_Model_Engine(servers=copy.deepcopy(servers))
        base_eng.run_simulation()
        base_av.append(base_eng.get_results()["availability"])

        pm_eng = PM_Model_Engine(servers=copy.deepcopy(servers))
        pm_eng.run_simulation()
        pm_av.append(pm_eng.get_results()["availability"])

    print(f"Średnie SLA bez PM: {np.mean(base_av):.6f}")
    print(f"Średnie SLA z  PM:  {np.mean(pm_av):.6f}")

if __name__ == "__main__":
    average_sla(runs=50)
