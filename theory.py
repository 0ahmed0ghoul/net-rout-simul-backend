def mm1k_theory(lam: float, mu: float, K: int) -> dict:
    """Steady-state theoretical metrics for an M/M/1/K queue."""
    rho = lam / mu

    if abs(rho - 1.0) < 1e-12:
        probabilities = [1.0 / (K + 1)] * (K + 1)
    else:
        denominator = sum(rho ** n for n in range(K + 1))
        probabilities = [(rho ** n) / denominator for n in range(K + 1)]

    p0 = probabilities[0]
    pk = probabilities[K]
    mean_number = sum(n * probabilities[n] for n in range(K + 1))
    mean_in_service = 1.0 - p0
    mean_queue = mean_number - mean_in_service
    effective_arrival_rate = lam * (1.0 - pk)

    mean_system_time = (
        mean_number / effective_arrival_rate
        if effective_arrival_rate > 0 else 0.0
    )
    mean_queue_wait = mean_system_time - (1.0 / mu)

    # Numerical rounding can produce a tiny negative value near zero.
    mean_queue_wait = max(0.0, mean_queue_wait)

    return {
        "traffic_intensity": rho,
        "state_probabilities": probabilities,
        "P0": p0,
        "PK": pk,
        "loss_probability": pk,
        "effective_arrival_rate": effective_arrival_rate,
        "mean_number_in_router": mean_number,
        "mean_number_in_service": mean_in_service,
        "mean_number_in_queue": mean_queue,
        "average_system_time": mean_system_time,
        "average_queue_waiting_time": mean_queue_wait,
        "theoretical_server_utilization": mean_in_service,
    }
