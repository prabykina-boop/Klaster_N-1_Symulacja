from cluster_engine import Base_Model_Engine
from pm_model import PM_Model_Engine
from server import Server
import copy
import numpy as np

def compare_models_shared_servers(pm_interval: float = 100.0, pm_duration: float = 2.0):
    # Ustal ziarno, żeby symulacje były powtarzalne
    seed = np.random.randint(0, 1_000_000)
    np.random.seed(seed)
    print(f"Użyte ziarno RNG: {seed}")

    # Tworzymy wspólną bazę serwerów (z tymi samymi wylosowanymi TTF)
    servers = [Server(i) for i in range(1, 4)]

    # Dwa zestawy serwerów z identycznym stanem początkowym
    base_servers = copy.deepcopy(servers)
    pm_servers = copy.deepcopy(servers)

    # Model bez PM
    base = Base_Model_Engine(servers=base_servers)
    base.run_simulation()
    base_result = base.get_results()

    # Model z PM
    pm = PM_Model_Engine(servers=pm_servers,
                         pm_interval=pm_interval,
                         pm_duration=pm_duration)
    pm.run_simulation()
    pm_result = pm.get_results()

    print("\n=== Porównanie modeli (te same dane początkowe serwerów) ===")
    print(f"Bez PM: dostępność = {base_result['availability']:.6f}, "
          f"awarii = {base_result['failures']}, napraw = {base_result['repairs']}")
    print(f"Z PM:   dostępność = {pm_result['availability']:.6f}, "
          f"awarii = {pm_result['failures']}, napraw = {pm_result['repairs']}, "
          f"PM = {pm_result['pm_count']}")

    delta = (pm_result['availability'] - base_result['availability']) * 100.0
    print(f"Różnica dostępności: {delta:+.2f} pp")

if __name__ == "__main__":
    compare_models_shared_servers(pm_interval=200.0, pm_duration=2.0)
