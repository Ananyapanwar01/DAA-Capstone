"""
Course: Design & Analysis of Algorithms (ETCCDA302)
Capstone Assignment: Mini-Courier Planner
Description: Integrates Merge Sort, 0/1 Knapsack DP, Dijkstra's Shortest Path,
             and Nearest-Neighbor TSP Approximation with runtime benchmarking.
"""

import heapq
import json
import os
import random
import time
from typing import Dict, List, Tuple


# ==============================================================================
# PHASE 2: PACKAGE PRIORITIZATION (MERGE SORT) & BOX FILLING (0/1 KNAPSACK DP)
# ==============================================================================

def merge_sort_parcels(parcels: List[dict]) -> List[dict]:
    """
    Sorts parcels using Merge Sort based on:
    1. Primary key: deadline (ascending - earlier deadlines first)
    2. Secondary key: priority (ascending - 1 is highest priority)
    3. Tertiary key: value (descending - higher value first)
    """
    if len(parcels) <= 1:
        return parcels

    mid = len(parcels) // 2
    left_half = merge_sort_parcels(parcels[:mid])
    right_half = merge_sort_parcels(parcels[mid:])

    return _merge(left_half, right_half)


def _merge(left: List[dict], right: List[dict]) -> List[dict]:
    sorted_list = []
    i = j = 0

    while i < len(left) and j < len(right):
        left_key = (left[i]["deadline"], left[i]["priority"], -left[i]["value"])
        right_key = (right[j]["deadline"], right[j]["priority"], -right[j]["value"])

        if left_key <= right_key:
            sorted_list.append(left[i])
            i += 1
        else:
            sorted_list.append(right[j])
            j += 1

    sorted_list.extend(left[i:])
    sorted_list.extend(right[j:])
    return sorted_list


def knapsack_box_filling(parcels: List[dict], max_capacity: int) -> Tuple[int, List[dict], List[List[int]]]:
    """
    Applies 0/1 Knapsack Dynamic Programming to select the optimal subset of parcels
    that maximizes total value without exceeding max_capacity.
    Returns: (max_value, selected_parcels, dp_table)
    """
    n = len(parcels)
    dp = [[0 for _ in range(max_capacity + 1)] for _ in range(n + 1)]

    for i in range(1, n + 1):
        weight = parcels[i - 1]["weight"]
        value = parcels[i - 1]["value"]
        for w in range(max_capacity + 1):
            if weight <= w:
                dp[i][w] = max(dp[i - 1][w], dp[i - 1][w - weight] + value)
            else:
                dp[i][w] = dp[i - 1][w]

    selected_parcels = []
    w = max_capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected_parcels.append(parcels[i - 1])
            w -= parcels[i - 1]["weight"]

    selected_parcels.reverse()
    return dp[n][max_capacity], selected_parcels, dp


# ==============================================================================
# PHASE 3: GRAPH PROCESSING (DIJKSTRA) & ROUTE MAKER (NEAREST-NEIGHBOR TSP)
# ==============================================================================

def dijkstra_shortest_paths(graph: Dict[str, List[Tuple[str, int]]], start: str) -> Tuple[Dict[str, int], Dict[str, str]]:
    """
    Computes shortest distances and predecessor paths from 'start' node to all
    reachable nodes using Dijkstra's algorithm with a binary min-heap.
    """
    distances = {node: float("inf") for node in graph}
    predecessors = {node: None for node in graph}
    distances[start] = 0

    priority_queue = [(0, start)]

    while priority_queue:
        current_dist, current_node = heapq.heappop(priority_queue)

        if current_dist > distances[current_node]:
            continue

        for neighbor, weight in graph[current_node]:
            distance = current_dist + weight
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                predecessors[neighbor] = current_node
                heapq.heappush(priority_queue, (distance, neighbor))

    return distances, predecessors


def reconstruct_path(predecessors: Dict[str, str], start: str, end: str) -> List[str]:
    """Reconstructs the exact road path between two nodes from Dijkstra predecessors."""
    path = []
    curr = end
    while curr is not None:
        path.append(curr)
        if curr == start:
            break
        curr = predecessors[curr]
    path.reverse()
    return path if path[0] == start else []


def nearest_neighbor_tsp(graph: Dict[str, List[Tuple[str, int]]], hub: str, stops: List[str]) -> Tuple[List[str], int, List[str]]:
    """
    Solves the delivery tour starting and ending at 'hub' visiting all unique 'stops'
    using the Nearest-Neighbor TSP heuristic backed by Dijkstra shortest distances.
    """
    unique_stops = list(set(stops))
    if hub in unique_stops:
        unique_stops.remove(hub)

    all_required_nodes = [hub] + unique_stops

    dist_matrix = {}
    path_matrix = {}
    for node in all_required_nodes:
        dists, preds = dijkstra_shortest_paths(graph, node)
        dist_matrix[node] = dists
        path_matrix[node] = preds

    unvisited = set(unique_stops)
    current_node = hub
    tour_stops = [hub]
    full_road_sequence = [hub]
    total_distance = 0

    while unvisited:
        nearest_stop = min(unvisited, key=lambda stop: dist_matrix[current_node][stop])
        leg_distance = dist_matrix[current_node][nearest_stop]

        if leg_distance == float("inf"):
            raise ValueError(f"Destination '{nearest_stop}' is unreachable from '{current_node}'.")

        total_distance += leg_distance
        leg_path = reconstruct_path(path_matrix[current_node], current_node, nearest_stop)
        full_road_sequence.extend(leg_path[1:])

        tour_stops.append(nearest_stop)
        unvisited.remove(nearest_stop)
        current_node = nearest_stop

    return_distance = dist_matrix[current_node][hub]
    total_distance += return_distance
    return_path = reconstruct_path(path_matrix[current_node], current_node, hub)
    full_road_sequence.extend(return_path[1:])
    tour_stops.append(hub)

    return tour_stops, total_distance, full_road_sequence


# ==============================================================================
# PHASE 4: PERFORMANCE BENCHMARKING & DEMONSTRATION RUNNER
# ==============================================================================

def run_courier_planner(parcels: List[dict], graph: Dict[str, List[Tuple[str, int]]], hub: str, capacity: int, verbose: bool = True):
    """Executes the end-to-end Mini-Courier Planner pipeline and records step runtimes."""
    timings = {}

    t0 = time.perf_counter()
    sorted_parcels = merge_sort_parcels(parcels)
    timings["merge_sort_ms"] = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    max_val, selected_parcels, dp_table = knapsack_box_filling(sorted_parcels, capacity)
    timings["knapsack_ms"] = (time.perf_counter() - t0) * 1000

    destinations = [p["destination"] for p in selected_parcels]
    t0 = time.perf_counter()
    tour_stops, total_km, full_path = nearest_neighbor_tsp(graph, hub, destinations)
    timings["routing_ms"] = (time.perf_counter() - t0) * 1000

    if verbose:
        print("=" * 70)
        print("MINI-COURIER PLANNER: EXECUTION REPORT")
        print("=" * 70)

        print("\n[1] PRIORITIZED PARCEL QUEUE (Merge Sort Output):")
        print(f"{'ID':<8} {'Destination':<15} {'Weight(kg)':<12} {'Deadline(h)':<13} {'Priority':<10} {'Value'}")
        print("-" * 70)
        for p in sorted_parcels:
            print(f"{p['id']:<8} {p['destination']:<15} {p['weight']:<12} {p['deadline']:<13} {p['priority']:<10} {p['value']}")

        total_weight = sum(p["weight"] for p in selected_parcels)
        print(f"\n[2] OPTIMAL PACKING PLAN (0/1 Knapsack DP | Max Capacity: {capacity} kg):")
        print(f"Selected Parcels : {[p['id'] for p in selected_parcels]}")
        print(f"Total Weight Used: {total_weight} / {capacity} kg")
        print(f"Total Value Score: {max_val}")

        print("\n[3] DP TABLE SAMPLE (First 6 Rows x First 11 Capacities):")
        for row in dp_table[:6]:
            print("  ", [f"{val:3d}" for val in row[:11]])

        print("\n[4] OPTIMIZED DELIVERY ROUTE (Dijkstra + Nearest-Neighbor TSP):")
        print(f"Stop Sequence    : {' -> '.join(tour_stops)}")
        print(f"Full Road Path   : {' -> '.join(full_path)}")
        print(f"Total Distance   : {total_km} km")

        print("\n[5] EXECUTION RUNTIMES:")
        print(f"  * Merge Sort       : {timings['merge_sort_ms']:.4f} ms")
        print(f"  * 0/1 Knapsack DP  : {timings['knapsack_ms']:.4f} ms")
        print(f"  * Dijkstra + TSP   : {timings['routing_ms']:.4f} ms")
        print("=" * 70)

    return timings


def benchmark_scalability():
    """Tests algorithm runtime across small, medium, and large synthetic datasets."""
    print("\n" + "=" * 70)
    print("PHASE 4: SCALABILITY BENCHMARKING ACROSS INPUT SIZES")
    print("=" * 70)
    print(f"{'Dataset Size':<16} {'Nodes':<8} {'Cap(W)':<8} {'Sort(ms)':<12} {'DP(ms)':<12} {'Route(ms)':<12}")
    print("-" * 70)

    configs = [
        ("Small (10)", 10, 8, 25),
        ("Medium (100)", 100, 25, 100),
        ("Large (500)", 500, 60, 250),
        ("Extra Large (1500)", 1500, 120, 500),
    ]

    results = []
    random.seed(42)
    for label, num_parcels, num_nodes, capacity in configs:
        nodes = ["Hub"] + [f"Loc_{i}" for i in range(1, num_nodes)]
        graph = {node: [] for node in nodes}
        for i in range(1, num_nodes):
            parent = nodes[random.randint(0, i - 1)]
            dist = random.randint(2, 20)
            graph[nodes[i]].append((parent, dist))
            graph[parent].append((nodes[i], dist))
        for _ in range(num_nodes * 2):
            u, v = random.sample(nodes, 2)
            dist = random.randint(2, 25)
            graph[u].append((v, dist))
            graph[v].append((u, dist))

        parcels = [
            {
                "id": f"P{i:04d}",
                "destination": random.choice(nodes[1:]),
                "weight": random.randint(1, 15),
                "deadline": random.randint(1, 24),
                "priority": random.randint(1, 3),
                "value": random.randint(10, 100),
            }
            for i in range(1, num_parcels + 1)
        ]

        t = run_courier_planner(parcels, graph, "Hub", capacity, verbose=False)
        results.append((label, t))
        print(f"{label:<16} {num_nodes:<8} {capacity:<8} {t['merge_sort_ms']:<12.4f} {t['knapsack_ms']:<12.4f} {t['routing_ms']:<12.4f}")

    return results


if __name__ == "__main__":
    dataset_path = os.path.join("datasets", "sample_gurugram_network.json")
    if os.path.exists(dataset_path):
        with open(dataset_path, "r") as f:
            data = json.load(f)
        city_graph = {k: [tuple(edge) for edge in v] for k, v in data["graph"].items()}
        sample_parcels = data["parcels"]
        capacity = data["vehicle_capacity"]
        hub = data["hub"]
    else:
        raise FileNotFoundError("Dataset file not found in datasets/sample_gurugram_network.json")

    run_courier_planner(sample_parcels, city_graph, hub=hub, capacity=capacity, verbose=True)
    benchmark_scalability()
