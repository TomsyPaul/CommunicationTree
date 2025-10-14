import random
import numpy as np
#import networkx as nx
#import matplotlib.pyplot as plt
import copy
import math
import datetime
#import sys
from collections import defaultdict, deque
import argparse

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
  if isleaf(root,edgelist):
    return 0
  else:
    childlist=[]
    for e in edgelist:
        if e[1] == vertex(root):
          childlist+=[(findcost(index(e[0]),edgelist=edgelist),edgelist[e])]
  #print(childlist)
  return schedule(childlist)     







#print(edges_dict)
#G = nx.Graph()
#G.add_weighted_edges_from(edges)
#edge_labels = nx.get_edge_attributes(G, "weight")
#nx.draw_networkx_edge_labels(G,edge_labels)
#plt.show()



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

# start_time=datetime.datetime.now()
# with open("output.txt",'a') as f:
#   print(start_time,"\n\n",file=f)


# with open("output.txt",'a') as f:
#   temp=0
#   global_tree_list=[]
#   for i in range(n):
#     trees=list(treelists[i][int(math.log2(n))].keys())
#     costs=list(treelists[i][int(math.log2(n))].values())
#     sorted_cost_indices=np.argsort(costs)
#     sorted_trees={trees[k]:costs[k] for k in sorted_cost_indices}
#     if len(sorted_trees) > 0:
#       global_tree_list+=[(trees[sorted_cost_indices[0]],costs[sorted_cost_indices[0]])]
#     print(sorted_trees,file=f)
#     temp+=len(sorted_trees)
#   print("No. of trees:",temp,file=f)
#   print(datetime.datetime.now()-start_time,"\n\n",file=f)
# global_tree_list.sort(key=lambda x:x[1])
# final_tree,final_root,final_cost=global_tree_list[0][0],global_tree_list[0][0][0],global_tree_list[0][1]
# #print(final_tree,final_root,final_cost)
# resultant_string=to_tree(final_tree,final_root)
# print(resultant_string)
# resultant_edges=resultant_string.split(',')
# edges_final=[]
# for i in resultant_edges:
#   edges_final+=[(index(i[0]),index(i[1]))]
# l=[]

# f1 = open("layout-up", "w")
# f2 = open("layout-down", "w")

# for edge in edges_final:
# #        print(edge[0],",",edge[1],sep="",end=" ")
#   f1.write(str(edge[0])+","+str(edge[1])+"\n")
#   l=[edge]+l
  
# for edge in l:
#   f2.write(str(edge[1])+","+str(edge[0])+"\n")

edges_dict={
'AB':9,
'AC':3,
'AE':4,
'AJ':3,
'BC':9,
'BF':8,
'BK':4,
'CD':2,
'CE':4,
'CF':9,
'CM':4,
'DE':2,
'DF':8,
'DG':9,
'DO':5,
'DP':4,
'EG':4,
'EN':3,
'FG':7,
'FH':9,
'FO':5,
'GH':5,
'GP':5,
'IJ':9,
'IK':3,
'IM':4,
'JK':9,
'JN':8,
'KL':2,
'KM':4,
'KN':9,
'LM':2,
'LN':8,
'LO':9,
'MO':4,
'NO':7,
'NP':9,
'OP':5
}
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


#my_root='A'
out_tree=build_spanning_tree(edges_dict,my_root,seed=seed)
#print(out_tree)
final_list=[]
for e in out_tree:
  final_list=[(e[1]+e[0],out_tree[e])]+final_list
#print(final_list)
final_tree={}
for edge,cost in final_list:
  final_tree[edge]=cost
#print(final_tree)   
tree_cost=findcost(index(my_root),final_tree)
print(tree_cost)

#print(final_tree,final_root,final_cost)
edges_final=to_tree(final_tree)
#print(edges_final)
#resultant_edges=resultant_string.split(',')
# edges_final=[]
# for i in resultant_edges:
#   edges_final+=[(index(i[0]),index(i[1]))]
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