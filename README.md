# Mini-Courier Planner (ETCCDA302 Capstone Assignment)

**Course:** Design & Analysis of Algorithms (ETCCDA302)  
**Programme:** B.Tech CSE & Specializations  
**University:** K.R. Mangalam University, Gurugram  

## Overview
The **Mini-Courier Planner** is an integrated Python prototype that optimizes parcel prioritization, vehicle capacity packing, and delivery route planning by combining classical algorithmic paradigms:
1. **Merge Sort** ($O(N \log N)$) — Multi-criteria parcel prioritization (Deadline, Priority, Value).
2. **0/1 Knapsack (Dynamic Programming)** ($O(N \cdot W)$) — Exact optimal subset selection within vehicle weight capacity.
3. **Dijkstra's Algorithm (Min-Heap)** ($O(K(V + E)\log V)$) — Shortest road path calculation across delivery hubs.
4. **Nearest-Neighbor TSP Approximation** ($O(K^2)$) — Polynomial-time heuristic for closed-loop delivery routing.

## Project Structure
```text
Mini_Courier_Planner_Capstone/
├── mini_courier_planner.py                 # Main Python source code
├── datasets/
│   └── sample_gurugram_network.json        # Sample city graph & parcel dataset
├── outputs/
│   ├── runtime_comparison_chart.png        # Phase 4 scalability runtime plot
│   └── sample_execution_trace.txt          # Captured console execution output
├── Capstone_Project_Report.docx            # Complete Phase 1–5 documentation report
└── README.md                               # Setup & execution instructions
```

## How to Run
Ensure Python 3.8+ is installed on your machine, then run:
```bash
python mini_courier_planner.py
```
