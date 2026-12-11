import random
import math
from collections import deque


def run_simulation(lam: float, mu: float, capacity: int,
                   packet_count: int, seed: int = 42) -> dict:
    """
    Discrete-event simulation of an M/M/1/K router.

    The first packet arrives at t=0. Service durations are generated
    for every packet, including packets that will be rejected.
    """
    rng = random.Random(seed)

    # Generate all arrival times. The first packet arrives at t=0.
    arrivals = [0.0]
    for _ in range(1, packet_count):
        u = rng.random()
        interarrival = -math.log(u) / lam
        arrivals.append(arrivals[-1] + interarrival)

    # Generate a service duration for EVERY packet before admission decisions.
    services = []
    for _ in range(packet_count):
        u = rng.random()
        services.append(-math.log(u) / mu)

    packets = []
    accepted_departures = []
    server_available = 0.0
    max_waiting_queue = 0
    event_changes = []

    for index, (arrival, service) in enumerate(zip(arrivals, services), start=1):
        # Packets departing at the arrival time have already left.
        while accepted_departures and accepted_departures[0] <= arrival:
            accepted_departures.pop(0)

        occupancy = len(accepted_departures)

        if occupancy >= capacity:
            packets.append({
                "id": index,
                "arrival": arrival,
                "status": "rejected",
                "start": None,
                "service": None,
                "departure": None,
                "wait": None,
                "system_time": None,
            })
            event_changes.append((arrival, 1, occupancy))
            continue

        start = max(arrival, server_available)
        departure = start + service
        waiting = start - arrival

        # If server_available > arrival, the server is busy and this
        # newly accepted packet joins the waiting queue.
        if server_available > arrival:
            max_waiting_queue = max(max_waiting_queue, occupancy)

        server_available = departure
        accepted_departures.append(departure)

        packets.append({
            "id": index,
            "arrival": arrival,
            "status": "accepted",
            "start": start,
            "service": service,
            "departure": departure,
            "wait": waiting,
            "system_time": departure - arrival,
        })

        event_changes.append((arrival, 1, occupancy + 1))
        event_changes.append((departure, -1, occupancy + 1))

    accepted = [p for p in packets if p["status"] == "accepted"]
    rejected_count = packet_count - len(accepted)

    simulation_duration = max(
        (p["departure"] for p in accepted), default=0.0
    )

    busy_time = sum(p["service"] for p in accepted)
    waits = [p["wait"] for p in accepted]
    system_times = [p["system_time"] for p in accepted]

    average_wait = sum(waits) / len(waits) if waits else 0.0
    average_system = sum(system_times) / len(system_times) if system_times else 0.0
    loss_probability = rejected_count / packet_count
    throughput = len(accepted) / simulation_duration if simulation_duration > 0 else 0.0
    utilization = busy_time / simulation_duration if simulation_duration > 0 else 0.0

    # Build N(t), with departures ordered before arrivals at equal times.
    events = []
    for p in packets:
        if p["status"] == "accepted":
            events.append((p["arrival"], 1, 1))
            events.append((p["departure"], 0, -1))

    events.sort(key=lambda e: (e[0], e[1]))
    count_in_router = 0
    timeline = [{"time": 0.0, "count": 0}]
    for event_time, _, change in events:
        count_in_router += change
        count_in_router = max(0, count_in_router)
        timeline.append({"time": event_time, "count": count_in_router})

    # Include a final zero point at the end of the simulation.
    if not timeline or timeline[-1]["time"] < simulation_duration:
        timeline.append({"time": simulation_duration, "count": 0})

    waiting_points = [
        {
            "id": p["id"],
            "waiting_time": p["wait"],
            "status": p["status"],
        }
        for p in packets
    ]

    # Convert None values to JSON-friendly nulls; the frontend can display "-".
    return {
        "parameters": {
            "lambda": lam, "mu": mu, "K": capacity,
            "N": packet_count, "seed": seed
        },
        "traffic_intensity": lam / mu,
        "simulation_duration": simulation_duration,
        "total_packets": packet_count,
        "accepted": len(accepted),
        "rejected": rejected_count,
        "loss_probability": loss_probability,
        "average_waiting_time": average_wait,
        "average_system_time": average_system,
        "max_queue_length": max_waiting_queue,
        "throughput": throughput,
        "server_utilization": utilization,
        "packets": packets,
        "router_timeline": timeline,
        "waiting_time_points": waiting_points,
    }
