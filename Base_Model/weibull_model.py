from scipy.stats import weibull_min
import numpy as np

# --- PARAMETRY ROZKŁADU WEIBULLA (TTF - Czas do Awarii) ---

BETA = 3.0   # shape (ß > 1 -> starzenie)
ETA = 600.0  # scale (typowy czas życia serwera w godzinach)
LOC = 0.0    # parametr położenia


def generate_server_ttf() -> float:

    ttf = weibull_min.rvs(c=BETA, scale=ETA, loc=LOC, size=1)[0]
    return max(0.01, ttf)

def generate_residual_ttf(age: float) -> float:
    if age < 0:
        age = 0.0

    Fa = weibull_min.cdf(age, c=BETA, scale=ETA, loc=LOC)

    u = np.random.rand()
    # F_cond = Fa + u * (1 - Fa)
    y = Fa + u * (1.0 - Fa)

    # Odwrócenie dystrybuanty: t_abs = F^{-1}(y)
    t_abs = weibull_min.ppf(y, c=BETA, scale=ETA, loc=LOC)
    t_res = max(0.01, t_abs - age)
    return t_res

def compute_pm_interval(target_fail_prob: float = 0.02) -> float:
    p = target_fail_prob
    t_pm = weibull_min.ppf(p, c=BETA, scale=ETA, loc=LOC)
    return float(t_pm)