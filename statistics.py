import math
from simulation import run_simulation


def mean_and_ci(values):
    """Sample mean and approximate two-sided 95% Student-t CI."""
    n = len(values)
    if n == 0:
        return {"mean": 0.0, "lower": 0.0, "upper": 0.0}
    mean = sum(values) / n
    if n < 2:
        return {"mean": mean, "lower": mean, "upper": mean}

    variance = sum((x - mean) ** 2 for x in values) / (n - 1)
    standard_error = math.sqrt(variance / n)

    # 1.96 is the large-sample 95% normal approximation.
    margin = 1.96 * standard_error
    return {
        "mean": mean,
        "lower": mean - margin,
        "upper": mean + margin,
    }


def replication_summary(lam, mu, capacity, packet_count,
                        replications=100, base_seed=42):
    loss_values = []
    wait_values = []

    for r in range(replications):
        result = run_simulation(
            lam=lam,
            mu=mu,
            capacity=capacity,
            packet_count=packet_count,
            seed=base_seed + r,
        )
        loss_values.append(result["loss_probability"])
        wait_values.append(result["average_waiting_time"])

    return {
        "replications": replications,
        "loss_probability": mean_and_ci(loss_values),
        "average_queue_waiting_time": mean_and_ci(wait_values),
        "note": "95% intervals use a normal approximation (mean ± 1.96 standard errors)."
    }
