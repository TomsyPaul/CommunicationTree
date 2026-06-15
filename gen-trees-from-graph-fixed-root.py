from itertools import combinations
from collections import defaultdict, deque
import find_cost
import argparse
import json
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
             if str(i)+str(j) not in list(edge_dict.keys()):
                  current_tree[str(j)+str(i)]=edge_dict[str(j)+str(i)]
             else:
                  current_tree[str(j)+str(i)]=edge_dict[str(i)+str(j)]     		
#			print(str(i)+str(j)+":"+str(edge_dict[str(i)+str(j)]))

      final_trees.append(current_tree)

    return final_trees

def generate_mst(edge_dict):
    nodes, edges = parse_graph(edge_dict)

    # add weights
    weighted_edges = []
    for k, w in edge_dict.items():
        weighted_edges.append((w, k[0], k[1]))

    weighted_edges.sort()

    uf = UnionFind(nodes)

    mst_edges = {}

    for w, u, v in weighted_edges:
        if uf.union(u, v):
            mst_edges[u+v]=w

        if len(mst_edges) == len(nodes) - 1:
            break

    return mst_edges

# ---------------------------
# Example
# ---------------------------
test_dict1={
'AB':2,
'AC':3,
'AF':1,
'AG':1,
'BC':4,
'CE':2,
'CF':6,
'DC':5,
'DE':3,
'EG':3,
'FE':6,
'FG':4,
}

mygraph = {
    'AB': 3,
    'AC': 4,
    'AD': 6,
    'AE': 4,
    'BC': 2,
    'BD': 4,
    'BE': 4,
    'BF': 4,
    'CD': 2,
    'CE': 4,
    'CF': 3,
    'CG': 7,
    'DE': 4,
    'DG': 2,
    'DH': 4,
    'EF': 7,
    'EG': 4,
    'EH': 6,
    'FG': 8,
    'FH': 3,
    'GH': 5
}

paper_dict={
'AB':3,
'AC':4,
'AD':6,
'CB':2,
'CD':2,
'CE':4,
'CF':3,
'CG':7,
'EB':4,
'EF':7,
'EH':6,
'FH':3,
'GD':2,
'GF':8,
'GH':5
}

K4={
'AB':1,
'AC':3,
'AD':2,
'BC':2,
'BD':4,
'CD':2
}

K5={
'AB':1,
'AC':3,
'AD':2,
'AE':3,
'BC':2,
'BD':4,
'BE':2,
'CD':2,
'CE':1,
'DE':3
}

K61={
'AB':1,
'AC':3,
'AD':2,
'AE':3,
'AF':1,
'BC':2,
'BD':4,
'BE':2,
'BF':1,
'CD':2,
'CE':1,
'CF':1,
'DE':3,
'DF':1,
'EF':1
}

K62={
'AB':1,
'AC':3,
'AD':2,
'AE':3,
'AF':2,
'BC':2,
'BD':4,
'BE':2,
'BF':2,
'CD':2,
'CE':1,
'CF':2,
'DE':3,
'DF':2,
'EF':2
}

K7={
'AB':1,
'AC':3,
'AD':2,
'AE':3,
'AF':1,
'AG':1,
'BC':2,
'BD':4,
'BE':2,
'BF':1,
'BG':2,
'CD':2,
'CE':1,
'CF':1,
'CG':3,
'DE':3,
'DF':1,
'DG':2,
'EF':1,
'EG':2,
'FG':1
}

#parser = argparse.ArgumentParser("My arguments")
#parser.add_argument("graph", help="Name of the graph to be used from the file", type=str)
#args = parser.parse_args()
#print(args.counter + 1)
#test_dict=find_cost.edges_dict
#test_dict=K62
#print("Testing..",args.graph)
test_dict=mygraph

mst = generate_mst(test_dict)

print("MST edges:")
print(mst,"\n")
numnodes=len(mst)+1

for root in range(numnodes):
  trees = rooted_trees_fixed_root(test_dict, chr(ord('A')+root))
  mylist=[]
  print("ROOT=",chr(ord('A')+root),"Trees=",len(trees))
  for t in trees:
    #print(t)
    mylist+=[(t,find_cost.findcost(root,edgelist=t))]
#    print("  ",find_cost.findcost(find_cost.index('A'),edgelist=t))
#  print(mylist)
  mylist.sort(key=lambda x: x[1])
#  print(mylist[0], "root=", chr(ord('A')+root),"MST: ",find_cost.findcost(root,edgelist=mst))
  print("MCCT = ", mylist[0][0],", Cost = ",mylist[0][1])
  print("")

