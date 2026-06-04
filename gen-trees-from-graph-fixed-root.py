from itertools import combinations
from collections import defaultdict, deque

# ---------------------------
# Parse graph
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
# Union-Find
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
# All spanning trees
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
# Root a tree at fixed node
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
# Rooted trees for a fixed root
# ---------------------------
def rooted_trees_fixed_root(edge_dict, root):
    nodes, edges = parse_graph(edge_dict)
    if root not in nodes:
        raise ValueError("Root node not in graph")

    spanning_trees = all_spanning_trees(nodes, edges)
    
    rooted_trees = []
    for tree in spanning_trees:
        rooted_trees.append(root_tree(tree, root))
    final_trees = []    
    #breakpoint()
    for tree in rooted_trees:
      current_tree={}
      for i in tree:
         for j in tree[i]:
             if str(i)+str(j) not in list(graph.keys()):
                  current_tree[str(j)+str(i)]=graph[str(j)+str(i)]
             else:
                  current_tree[str(j)+str(i)]=graph[str(i)+str(j)]     		
#			print(str(i)+str(j)+":"+str(graph[str(i)+str(j)]))

      final_trees.append(current_tree)

    return final_trees


# ---------------------------
# Example
# ---------------------------
graph = {
    'AB': 3,
    'AC': 4,
    'AD': 6,
    'BC': 2,
    'BE': 4,
    'CD': 2,
    'CE': 4,
    'CF': 3,
    'CG': 7,
    'DG': 2,
    'EF': 7,
    'EH': 6,
    'FG': 8,
    'FH': 3,
    'GH': 5
}

root = 'A'
trees = rooted_trees_fixed_root(graph, root)

for t in trees:
    print(t)
print(len(trees))
