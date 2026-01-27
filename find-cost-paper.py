from itertools import combinations
from collections import defaultdict, deque


import random
import numpy as np
#import networkx as nx
#import matplotlib.pyplot as plt
import copy
import math
import datetime
#import sys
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
def vertex(i):
  return chr(ord('A')+i)

def index(vertex):
  return ord(vertex)-ord('A')

def ispower(base,result):
  i=0
  while base**i < result:
    i+=1
  return base**i == result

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
#     if e[0] == vertex(index) or e[1] == vertex(index):
    if e[1] == vertex(index):
      edges += [e],
  if len(edges) == 0:
    return True
  return False  

def findcost(root,edgelist):
  if isleaf(root,edgelist):
    return 0
  else:
    childlist=[]
    for e in edgelist:
        # newlist=copy.copy(edgelist)
        # del newlist[e]
        # if e[0] == vertex(root):
        #   childlist+=[(findcost(index(e[1]),edgelist=newlist),edgelist[e])]
        if e[1] == vertex(root):
          childlist+=[(findcost(index(e[0]),edgelist=edgelist),edgelist[e])]
          
  print(childlist)
  return schedule(childlist)     

# def construct_tree(n,edges_dict):
#   tree_edges={}

# tree_dict={
#    'AB':5,
#    'BC':7,
#    'DC':3,
#    'CG':6,
#    'EF':2,
#    'FG':8,
#    'HG':1,
#    'GO':10,
#    'IJ':1,
#    'JK':9,
#    'LK':1,
#    'KO':4,
#    'MN':7,
#    'NO':3,
#    'PO':6
# }

# tree_dict={
#    'BA':4,
#    'CA':7,
#    'DA':6,
#    'EB':4,
#    'FB':2,
#    'GF':2,
#    'HC':8,
#    }
tree_dict1={
   'DC':2,
   'CA':4,
   'BA':3,
   'EB':4,
   'FE':7,
   'GF':8,
   'HE':6,
   }
tree_dict2={
   'DA':6,
   'CB':2,
   'BA':3,
   'EB':4,
   'FC':3,
   'GF':8,
   'HE':6,
   }
tree_dict3={
   'DA':6,
   'CA':4,
   'BA':3,
   'EB':4,
   'FG':8,
   'GD':2,
   'HG':5,
   }
tree_dict4={'DA': 6, 'GD': 2, 'CG': 7, 'FG': 8, 'HG': 5, 'EH': 6, 'BE': 4}

#print(isleaf(3,tree_dict))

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
i=0
MC=100000000

for t in trees:
    i+=1
    print("\n\nTree No."+str(i))
    print(t)
    f=findcost(index(root),edgelist=t)
    print("Cost=",f)
    if f<MC:
        MC=f
        MCCT=t
        CTid=i
print(len(trees))
print("Minimum Cost=",MC)
print("MCCT is",MCCT)
print("Tree number",CTid)

root = 'B'
trees = rooted_trees_fixed_root(graph, root)
i=0
MC=100000000

for t in trees:
    i+=1
    print("\n\nTree No."+str(i))
    print(t)
    f=findcost(index(root),edgelist=t)
    print("Cost=",f)
    if f<MC:
        MC=f
        MCCT=t
        CTid=i
print(len(trees))
print("Minimum Cost=",MC)
print("MCCT is",MCCT)
print("Tree number",CTid)

root = 'C'
trees = rooted_trees_fixed_root(graph, root)
i=0
MC=100000000

for t in trees:
    i+=1
    print("\n\nTree No."+str(i))
    print(t)
    f=findcost(index(root),edgelist=t)
    print("Cost=",f)
    if f<MC:
        MC=f
        MCCT=t
        CTid=i
print(len(trees))
print("Minimum Cost=",MC)
print("MCCT is",MCCT)
print("Tree number",CTid)


root = 'D'
trees = rooted_trees_fixed_root(graph, root)
i=0
MC=100000000

for t in trees:
    i+=1
    print("\n\nTree No."+str(i))
    print(t)
    f=findcost(index(root),edgelist=t)
    print("Cost=",f)
    if f<MC:
        MC=f
        MCCT=t
        CTid=i
print(len(trees))
print("Minimum Cost=",MC)
print("MCCT is",MCCT)
print("Tree number",CTid)

root = 'E'
trees = rooted_trees_fixed_root(graph, root)
i=0
MC=100000000

for t in trees:
    i+=1
    print("\n\nTree No."+str(i))
    print(t)
    f=findcost(index(root),edgelist=t)
    print("Cost=",f)
    if f<MC:
        MC=f
        MCCT=t
        CTid=i
print(len(trees))
print("Minimum Cost=",MC)
print("MCCT is",MCCT)
print("Tree number",CTid)

root = 'F'
trees = rooted_trees_fixed_root(graph, root)
i=0
MC=100000000

for t in trees:
    i+=1
    print("\n\nTree No."+str(i))
    print(t)
    f=findcost(index(root),edgelist=t)
    print("Cost=",f)
    if f<MC:
        MC=f
        MCCT=t
        CTid=i
print(len(trees))
print("Minimum Cost=",MC)
print("MCCT is",MCCT)
print("Tree number",CTid)

root = 'G'
trees = rooted_trees_fixed_root(graph, root)
i=0
MC=100000000

for t in trees:
    i+=1
    print("\n\nTree No."+str(i))
    print(t)
    f=findcost(index(root),edgelist=t)
    print("Cost=",f)
    if f<MC:
        MC=f
        MCCT=t
        CTid=i
print(len(trees))
print("Minimum Cost=",MC)
print("MCCT is",MCCT)
print("Tree number",CTid)

root = 'H'
trees = rooted_trees_fixed_root(graph, root)
i=0
MC=100000000

for t in trees:
    i+=1
    print("\n\nTree No."+str(i))
    print(t)
    f=findcost(index(root),edgelist=t)
    print("Cost=",f)
    if f<MC:
        MC=f
        MCCT=t
        CTid=i
print(len(trees))
print("Minimum Cost=",MC)
print("MCCT is",MCCT)
print("Tree number",CTid)
# print(findcost(index('A'),edgelist=tree_dict4))
# 
# print(findcost(index('A'),edgelist=tree_dict1))

'''
print(findcost(index('A'),edgelist=tree_dict1))
>>> %Run find-cost.py
[(0, 2)]
[(0, 8)]
[(8, 7), (0, 6)]
[(15, 4)]
[(2, 4), (19, 3)]
22

print(findcost(index('A'),edgelist=tree_dict2))
>>> %Run find-cost.py
[(0, 8)]
[(8, 3)]
[(0, 6)]
[(11, 2), (6, 4)]
[(0, 6), (13, 3)]
16

print(findcost(index('A'),edgelist=tree_dict3))
>>> %Run find-cost.py
[(0, 8), (0, 5)]
[(13, 2)]
[(0, 4)]
[(15, 6), (0, 4), (4, 3)]
21

'''
