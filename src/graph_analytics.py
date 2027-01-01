class UnionFind:
    """Disjoint-set data structure for graph connectivity."""

    def __init__(self, nodes):

        # Data Structure Initialisation:
        # Initially, every node belongs to its own component

        self.parent = {node: node for node in nodes}
        self.size = {node: 1 for node in nodes}

    def find(self, node):

        # Path Compression:
        # Reduce the depth of the disjoint-set structure

        if self.parent[node] != node:
            self.parent[node] = self.find(
                self.parent[node]
            )

        return self.parent[node]

    def union(self, u, v):

        root_u = self.find(u)
        root_v = self.find(v)

        # Connectivity Detection:
        # Nodes in the same component are already connected

        if root_u == root_v:
            return False

        # Union by Size:
        # Attach the smaller component to the larger one

        if self.size[root_u] < self.size[root_v]:
            root_u, root_v = root_v, root_u

        self.parent[root_v] = root_u
        self.size[root_u] += self.size[root_v]

        return True


def find_path_dfs(adjacency, start, target):
    """Recover a path between two connected nodes."""

    # Depth-First Search:
    # Explore nodes using an explicit stack

    stack = [start]
    parent = {start: None}

    while stack:

        current = stack.pop()

        if current == target:

            # Path Reconstruction:
            # Recover the path using parent pointers

            path = []

            while current is not None:
                path.append(current)
                current = parent[current]

            return path[::-1]

        for neighbour in adjacency[current]:

            if neighbour not in parent:
                parent[neighbour] = current
                stack.append(neighbour)

    return None


def first_cycle_causing_edge(nodes, edges):
    """Find the first edge creating a cycle in a simple graph."""

    nodes = list(nodes)

    uf = UnionFind(nodes)

    # Adjacency List Representation:
    # Store the edges accepted before cycle formation

    adjacency = {
        node: [] for node in nodes
    }

    seen_edges = set()

    # Incremental Graph Processing:
    # Process undirected edges in the supplied order

    for index, (u, v) in enumerate(edges, start=1):

        if u not in adjacency or v not in adjacency:
            raise ValueError("Unknown edge endpoint")

        edge_key = frozenset((u, v))

        if u == v or edge_key in seen_edges:
            raise ValueError(
                "Expected unique edges without self-loops"
            )

        seen_edges.add(edge_key)

        # Cycle Detection:
        # Adding an edge between connected nodes forms a cycle

        if not uf.union(u, v):

            path = find_path_dfs(
                adjacency,
                u,
                v
            )

            return {
                "edge_index": index,
                "cycle_edge": (u, v),
                "cycle_path": path + [u],
                "cycle_length": len(path)
            }

        adjacency[u].append(v)
        adjacency[v].append(u)

    return None