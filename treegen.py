import random
import numpy as np
import copy
import math
import datetime
from collections import defaultdict, deque
import argparse
global comp_cost
#comp_cost=[2,1,1,1,2,4]
#comp_cost=[2,1,1,1, 2,4,1,2, 12,3,1,2, 8,9,5,8]
comp_cost=[0 for i in range(16)]
def vertex(i):
  return chr(ord('A')+i)

def index(vertex):
  return ord(vertex)-ord('A')

def ispower(base,result):
  i=0
  while base**i < result:
    i+=1
  return base**i == result

def to_tree(input):
   tree_list=[]
   for edge in input:
      tree_list+=[(index(edge[0]),index(edge[1]),input[edge])]
   return tree_list 

def to_tree_list(input,edge_dict):
   tree_list=[]
   for f,t in input:      
      tree_list+=[(f,t,edge_dict[vertex(f)+vertex(t) if f<t else vertex(t)+vertex(f)])]
   return tree_list 

def schedule(childrenlist):
  cost=0
  childrenlist.sort()
  for (start,duration) in childrenlist:
    if start>cost:
      cost=start
    cost+=duration
  return cost

def isleaf(index,edge_dict):
  edges=[]
  for e in edge_dict:
    if e[0] == vertex(index) or e[1] == vertex(index):
      edges += [e],
  if len(edges) == 1:
    return True
  return False  

def findcost(root,edgelist):
  global comp_cost
  if isleaf(root,edgelist):
    return 0
  else:
    childlist=[]
    for e in edgelist:
        if e[1] == vertex(root):
          childlist+=[(findcost(index(e[0]),edgelist=edgelist),edgelist[e])]
  #print(childlist)
  mycost=schedule(childlist)
  if mycost<comp_cost[root]:
     mycost=comp_cost[root]
  return mycost     

def rearrange(root,tree,vertex_costs):
  if isleaf(root,tree):
    return []
  else:
    childlist=[]
    treelists=[]
    for e in tree:
        if e[1] == vertex(root):
          #childlist+=[(rearrange(index(e[0]),tree=tree),vertex_costs)]
          childlist+=[(vertex_costs[e[0]],tree[e],index(e[0]))]
  #print(childlist)
  cost=0
  childlist.sort()
  for (start,duration,child) in childlist:
    treelists+=rearrange(child,tree,vertex_costs)
    treelists+=[(child,root)]
    # if start>cost:
    #   cost=start
    # cost+=duration
  return treelists


  #return schedule(childlist)     




def build_spanning_tree(edge_dict, root, seed=None):#Created using ChatGPT on 14/10/2025
    """
    Build a random spanning tree (no cycles) from a weighted graph, rooted at 'root'.
    Edges in output are always parent→child (e.g., 'AB' means A is parent of B).

    Input:  {'AB': 4, 'BC': 2, ...}
    Output: {'AB': 4, 'AC': 2, ...}  # all parent→child edges
    """
    if seed is not None:
        random.seed(seed)  # For reproducibility if desired

    # Build adjacency list (undirected graph)
    adj = defaultdict(list)
    for edge, weight in edge_dict.items():
        if len(edge) != 2:
            raise ValueError(f"Invalid edge key '{edge}': must be 2 letters like 'AB'")
        u, v = edge[0], edge[1]
        adj[u].append((v, edge_dict[edge]))
        adj[v].append((u, edge_dict[edge]))

    visited = set([root])
    queue = deque([root])
    tree_edges = {}

    # BFS-based random spanning tree
    while queue:
        node = queue.popleft()

        # Shuffle neighbors for randomness
        neighbors = adj[node][:]
        random.shuffle(neighbors)

        for neighbor, weight in neighbors:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)

                # Edge must be parent → child (from current node)
                edge_key = node + neighbor
                tree_edges[edge_key] = weight

                # Stop when spanning tree complete
                if len(tree_edges) == len(adj) - 1:
                    return tree_edges

    return tree_edges

def find_longest_path(tree_dict, root):#Created using ChatGPT on 14/10/2025
    """
    Given a rooted weighted tree in {'AB': weight, ...} format,
    compute the longest path length (sum of edge weights from root to any leaf).
    
    :param tree_dict: dict with parent→child edges, e.g. {"AB": 4, "AC": 2, "CD": 3}
    :param root: root vertex (e.g. "A")
    :return: (max_distance, path_list)
    """

    # Build adjacency list for parent→children
    children = defaultdict(list)
    for edge, weight in tree_dict.items():
        parent, child = edge[0], edge[1]
        children[parent].append((child, weight))

    max_distance = 0
    max_path = []

    def dfs(node, current_weight, path):
        nonlocal max_distance, max_path
        # If node has no children, it's a leaf
        if node not in children:
            if current_weight > max_distance:
                max_distance = current_weight
                max_path = path[:]
            return
        # Recurse through children
        for child, weight in children[node]:
            dfs(child, current_weight + weight, path + [child])

    dfs(root, 0, [root])
    return max_distance, max_path

edges_dict={
'AB':5,
'BC':7,
'CD':3,
'CG':6,
'EF':2,
'FG':8,
'GH':1,
'GO':10,
'IJ':1,
'JK':9,
'KL':1,
'KO':4,
'MN':7,
'NO':3,
'OP':6,
}
# edges_dict={
# 'AB':1,
# 'AC':3,
# 'BE':2,
# 'BF':2,
# 'DF':2,
# }

vertex_list=[]
for f in edges_dict:
  vertex_list += f[0]
  vertex_list += f[1]
n=len(set(vertex_list))  

parser = argparse.ArgumentParser()
parser.add_argument("--seed", type=int)
parser.add_argument("--root")
args = parser.parse_args()
seed = int(args.seed)
my_root = args.root
out_tree=build_spanning_tree(edges_dict,my_root,seed=seed)

longest_dist, longest_path = find_longest_path(out_tree, my_root)

#print(f"Longest root-to-leaf path from {my_root}: {' → '.join(longest_path)}")
#print(f"Total weight: {longest_dist}")

final_list=[]
total_cost=0
for e in out_tree:
  final_list=[(e[1]+e[0],out_tree[e])]+final_list
  total_cost+=out_tree[e]
final_tree={}
for edge,cost in final_list:
  final_tree[edge]=cost
tree_cost=findcost(index(my_root),final_tree)
print(f"{tree_cost},{total_cost},{longest_dist}")
#print("final_tree=",final_tree)

vertex_costs={}
for v in set(vertex_list):
   vertex_costs[v]=findcost(index(v),final_tree)
#vertex_costs=list(vertex_costs)
#vertex_costs.sort()
#print(vertex_costs)
rearranged_tree=rearrange(index(my_root),final_tree,vertex_costs)   
#print("rearranged_tree=",rearranged_tree)

edges_final=to_tree_list(rearranged_tree,edges_dict)
#edges_final=to_tree(final_tree)
#print("edges_temp",edges_temp)

#edges_final=[]
#for e in edges_temp:
#  edges_final=edges_final+[(e[1],e[0],e[2])]
#print("final_list",edges_final)

l=[]

f1 = open("layout-up", "w")
f2 = open("layout-down", "w")

for edge in edges_final:
# #        print(edge[0],",",edge[1],sep="",end=" ")
  f1.write(str(edge[0])+","+str(edge[1])+","+str(edge[2])+"\n")
  l=[edge]+l
  
for edge in l:
  f2.write(str(edge[1])+","+str(edge[0])+","+str(edge[2])+"\n")


#return tree_cost
