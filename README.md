# Visual Algorithm Laboratory

An interactive desktop application built with Python and `customtkinter` to visualize the internal mechanics, memory operations, and asymptotic complexities ($\Theta$) of fundamental algorithms and data structures.

> **Note:** The graphical user interface (labels, buttons, and traces) is in **French**.

## Modules & Features

### 1. Sorting Algorithms
* **Algorithms:** Quick Sort, Merge Sort, Selection Sort, Insertion Sort.
* **Visualization:** Step-by-step playback (`<`, `Play/Pause`, `>`) with live comparison and swap/write counters.
* **Complexity Highlights:** Illustrates the $\Theta(n)$ auxiliary memory space required by Merge Sort during extraction/merging phases, alongside worst-case vs. average-case time bounds.

### 2. Binary Search Trees (BST)
* **Operations:** Dynamic insertion and depth-first traversals (Pre-order, In-order, Post-order).
* **Complexity Highlights:** Demonstrates how In-order traversal yields a sorted sequence and illustrates worst-case $\Theta(n)$ degradation on unbalanced insertions.

### 3. Graph Theory (Dijkstra's Algorithm)
* **Operations:** Shortest path computation between selectable nodes on a weighted undirected graph.
* **Visualization:** Dual view combining graph edge relaxation with a live memory trace table (`Distances` and `Predecessors`).
* **Complexity Highlights:** $O(V^2)$ implementation.
  <img width="978" height="766" alt="image" src="https://github.com/user-attachments/assets/fa45b8e3-b1de-40a7-b677-648daad00666" />


### 4. Binary Search
* **Operations:** Iterative search on a sorted array with dynamic `Left`, `Mid`, and `Right` pointers.
* **Complexity Highlights:** $\Theta(\log n)$ time complexity and $\Theta(1)$ auxiliary space.

### 5. Binary Heaps (Min-Heap / Max-Heap)
* **Operations:** Linear-time `Build-Heap` ($\Theta(n)$) and `Extract-Root` ($\Theta(\log n)$).
* **Visualization:** Synchronized dual representation showing both the logical binary tree and its underlying contiguous array ($2i+1$ and $2i+2$ indexing).

  <img width="978" height="766" alt="image" src="https://github.com/user-attachments/assets/c4bd6787-738d-47f5-87a0-e7e5d5832b5c" />


### 6. Hash Tables
* **Operations:** Selectable hash functions (`Modulo`, `ASCII Sum`, `Polynomial Rolling Hash`) with **Linear Probing** collision resolution.
* **Dynamic Rehashing:** Automatic table doubling and $\Theta(n)$ key redistribution when the load factor $\alpha$ reaches $2/3$.

## Architecture

* **Pure Algorithmic Engines (`tris.py`, `arbres.py`, `graphes.py`, `recherches.py`, `tas.py`, `hachage.py`):** Decoupled from the GUI using Python generators (`yield`) to emit intermediate states at each critical operation.
* **GUI Player (`main.py`):** Consumes generator states into a frame buffer, enabling forward/backward stepping and adjustable playback speed without blocking the Tkinter event loop.

## Installation & Usage

```bash
git clone [https://github.com/danil-gdch/simulateur-visuel-algorithmes.git](https://github.com/danil-gdch/simulateur-visuel-algorithmes.git)
cd simulateur-visuel-algorithmes
pip install customtkinter
python main.py
