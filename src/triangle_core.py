class Graph:
    
    def __init__(self, n, edges):
        """
        Build an undirected graph using a compact adjacency-array structure.

        Parameters
        ----------
        n : int
            Number of vertices. Vertices are assumed to be numbered from 0 to n - 1.

        edges : list[tuple[int, int]]
            List of undirected edges. For example, (u, v) means there is an edge
            between vertex u and vertex v.
        """

        # Number of vertices
        self.n = n

        # Number of undirected edges
        self.m = len(edges)

        # degree[v] stores the degree of vertex v
        degree = [0] * n

        # Count the degree of each vertex
        for u, v in edges:
            degree[u] += 1
            degree[v] += 1

        # offsets[v] stores the starting position of vertex v's neighbors
        # in the indices array.
        #
        # The neighbors of vertex v are stored in:
        #
        # indices[offsets[v] : offsets[v + 1]]
        self.offsets = [0] * (n + 1)

        # Build prefix sums from the degree array
        for v in range(n):
            self.offsets[v + 1] = self.offsets[v] + degree[v]

        # indices stores all adjacency lists in one flat array.
        # Since the graph is undirected, each edge is stored twice:
        # u -> v and v -> u.
        self.indices = [0] * (2 * self.m)

        # cursor[v] points to the next free position in vertex v's adjacency area
        cursor = self.offsets[:-1].copy()

        # Fill the adjacency array
        for u, v in edges:
            self.indices[cursor[u]] = v
            cursor[u] += 1

            self.indices[cursor[v]] = u
            cursor[v] += 1

        # Sort each vertex's adjacency list.
        # This makes edge lookup efficient using binary search.
        for v in range(n):
            start = self.offsets[v]
            end = self.offsets[v + 1]
            self.indices[start:end] = sorted(self.indices[start:end])

    def neighbors(self, v):
        """
        Return all neighbors of vertex v.

        Example
        -------
        If vertex 1 is connected to 0, 2, and 3,
        then neighbors(1) returns [0, 2, 3].
        """

        start = self.offsets[v]
        end = self.offsets[v + 1]
        return self.indices[start:end]

    def degree(self, v):
        """
        Return the degree of vertex v.

        Example
        -------
        If vertex 1 has three neighbors,
        then degree(1) returns 3.
        """

        return self.offsets[v + 1] - self.offsets[v]

    def has_edge(self, u, v):
        """
        Return True if there is an edge between u and v.

        The adjacency list of u is sorted, so binary search can be used.

        Example
        -------
        If the graph contains edge (0, 2), then has_edge(0, 2) returns True.
        If the graph does not contain edge (0, 4), then has_edge(0, 4) returns False.
        """

        left = self.offsets[u]
        right = self.offsets[u + 1] - 1

        while left <= right:
            mid = (left + right) // 2

            if self.indices[mid] == v:
                return True
            elif self.indices[mid] < v:
                left = mid + 1
            else:
                right = mid - 1

        return False

# Import Python Standard Library modules here if needed.

from typing import Dict, List, Tuple
import heapq

class KTriangleIndex:

    """K-triangle core index.

    Students should implement this class. The input graph has already been
    loaded as Graph and is available as self.graph.

    Add helper methods and fields inside this class as needed, but do not change
    the public signatures of build() and query().
    """

    # initialize the required variables 

    def __init__(self, graph: "Graph"):
        
        self.graph = graph
        self.kt = [0 for _ in range(graph.n)]
        self.triangles: List[Tuple[int, int, int]] = []
        self.components: Dict[int, Dict[int, List[int]]] = {}
    
    # build the index
    def build(self) -> None:

        """Build the k-triangle core index.

        This method is called once before any query is evaluated.
        """

        n = self.graph.n

        # triangles_by_vertex tells which triangles each vertex belongs to
        triangles, triangles_by_vertex = self._enumerate_triangles()
        self.triangles = triangles

        # it counts how many triangles each vertex belongs to, 
        # using len() to count the number
        support = [len(triangles_by_vertex[v]) for v in range(n)]

        active_vertex = [True] * n
        active_triangle = [True] * len(triangles)

        # It creates a priority queue,
        # It always removes the vertex with the smallest support first
        heap = [(support[v], v) for v in range(n)]
        heapq.heapify(heap)
        current_core = 0

        while heap:

            supp, v = heapq.heappop(heap)

            if not active_vertex[v] or supp != support[v]:
                continue
        
            # It assigns the triangle core number for vertex v.
            current_core = max(current_core, supp)
            self.kt[v] = current_core
            active_vertex[v] = False

            # Now the code looks at every triangle containing vertex v.
            for tid in triangles_by_vertex[v]:

                if not active_triangle[tid]:
                    continue

                active_triangle[tid] = False

                for u in triangles[tid]:

                    if active_vertex[u]:
                        support[u] -= 1
                        heapq.heappush(heap, (support[u], u))

        self._build_component_index()

    def query(self, k: int, v: int) -> List[int]:

        """Return the indexed k-triangle component containing v.

        The return value must be a Python list of vertex IDs.

        Example return value:

            [0, 1, 2, 3, 4, 5]
        """

        if v < 0 or v >= self.graph.n or self.kt[v] < k:
            return []
        
        return self.components.get(k, {}).get(v, [])

    def _enumerate_triangles(self) -> Tuple[List[Tuple[int, int, int]], List[List[int]]]:

        n = self.graph.n
        degree = [self.graph.degree(v) for v in range(n)]
        rank = sorted(range(n), key=lambda v: (degree[v], v))
        order = [0] * n

        for i, v in enumerate(rank):
            order[v] = i

        forward = [[] for _ in range(n)]

        for u in range(n):
            for v in self.graph.neighbors(u):

                if order[u] < order[v]:
                    forward[u].append(v)

        triangles: List[Tuple[int, int, int]] = []
        triangles_by_vertex: List[List[int]] = [[] for _ in range(n)]

        for u in range(n):

            nbrs = forward[u]
            for i in range(len(nbrs)):

                v = nbrs[i]
                for j in range(i + 1, len(nbrs)):

                    w = nbrs[j]

                    if self.graph.has_edge(v, w):

                        tid = len(triangles)
                        tri = (u, v, w)
                        triangles.append(tri)

                        triangles_by_vertex[u].append(tid)
                        triangles_by_vertex[v].append(tid)
                        triangles_by_vertex[w].append(tid)

        return triangles, triangles_by_vertex

    def _build_component_index(self) -> None:

        self.components = {}
        max_core = max(self.kt, default=0)

        for k in range(1, max_core + 1):
            triangle_adj = [[] for _ in range(self.graph.n)]

            for a, b, c in self.triangles:

                if self.kt[a] >= k and self.kt[b] >= k and self.kt[c] >= k:

                    triangle_adj[a].append(b)
                    triangle_adj[a].append(c)
                    triangle_adj[b].append(a)
                    
                    triangle_adj[b].append(c)
                    triangle_adj[c].append(a)
                    triangle_adj[c].append(b)

            seen = [False] * self.graph.n
            level_components: Dict[int, List[int]] = {}

            for start in range(self.graph.n):

                if seen[start] or self.kt[start] < k:
                    continue

                stack = [start]
                seen[start] = True
                component = []

                while stack:

                    u = stack.pop()
                    component.append(u)

                    for w in triangle_adj[u]:

                        if not seen[w]:
                            seen[w] = True
                            stack.append(w)

                component.sort()
                for u in component:
                    level_components[u] = component

            self.components[k] = level_components

