from itertools import combinations
from collections import defaultdict, deque

# ---------------------------
# Step 1: Parse graph
# ---------------------------
def parse_graph(edge_dict):
    nodes = set()
    edges = []

    for k in edge_dict:
        u, v = k[0], k[1]
        nodes.update([u, v])
        edges.append((u, v))

    return nodes, edges


# ---------------------------
# Step 2: Union-Find (for cycle check)
# ---------------------------
class UnionFind:
    def __init__(self, nodes):
        self.parent = {n: n for n in nodes}

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        self.parent[rb] = ra
        return True


# ---------------------------
# Step 3: Generate all spanning trees
# ---------------------------
def all_spanning_trees(nodes, edges):
    n = len(nodes)
    trees = []

    for combo in combinations(edges, n - 1):
        uf = UnionFind(nodes)
        valid = True

        for u, v in combo:
            if not uf.union(u, v):
                valid = False
                break

        if valid:
            trees.append(combo)

    return trees


# ---------------------------
# Step 4: Root a tree
# ---------------------------
def root_tree(edges, root):
    adj = defaultdict(list)
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)

    rooted = defaultdict(list)
    visited = {root}
    queue = deque([root])

    while queue:
        node = queue.popleft()
        for nbr in adj[node]:
            if nbr not in visited:
                visited.add(nbr)
                rooted[node].append(nbr)
                queue.append(nbr)

    return dict(rooted)


# ---------------------------
# Step 5: Generate all rooted trees
# ---------------------------
def all_rooted_trees(edge_dict):
    nodes, edges = parse_graph(edge_dict)
    spanning_trees = all_spanning_trees(nodes, edges)

    rooted_trees = []

    for tree in spanning_trees:
        for root in nodes:
            rooted_trees.append({
                "root": root,
                "tree": root_tree(tree, root)
            })

    return rooted_trees


# ---------------------------
# Example usage
# ---------------------------
graph = {
    'AB': 10,
    'AC': 15,
    'BC': 20,
    'BD': 25,
    'CD': 30
}

trees = all_rooted_trees(graph)

for t in trees:
    print(f"Root: {t['root']}, Tree: {t['tree']}")