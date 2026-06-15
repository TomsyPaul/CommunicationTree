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
#'AJ':3,
'BC':9,
'BF':8,
#'BK':4,
'CD':2,
'CE':4,
'CF':9,
#'CM':4,
'DE':2,
'DF':8,
'DG':9,
#'DO':5,
#'DP':4,
'EG':4,
#'EN':3,
'FG':7,
'FH':9,
#'FO':5,
'GH':5,
#'GP':5,
#'IJ':9,
#'IK':3,
#'IM':4,
#'JK':9,
#'JN':8,
#'KL':2,
#'KM':4,
#'KN':9,
#'LM':2,
#'LN':8,
#'LO':9,
#'MO':4,
#'NO':7,
#'NP':9,
#'OP':5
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
    if e[0] == vertex(index) or e[1] == vertex(index):
      edges += [e],
  if len(edges) == 1:
    return True
  return False  

def findcost(root,edgelist):
#  if isleaf(root,edgelist):
  if not edgelist:
    return 0
  else:
    childlist=[]
    for e in edgelist:
        newlist=copy.copy(edgelist)
        del newlist[e]
        if e[0] == vertex(root):
          childlist+=[(findcost(index(e[1]),edgelist=newlist),edgelist[e])]
        if e[1] == vertex(root):
          childlist+=[(findcost(index(e[0]),edgelist=newlist),edgelist[e])]
  #print(vertex(root),childlist)
  return schedule(childlist)     

# def construct_tree(n,edges_dict):
#   tree_edges={}

tree_dict={
   'AB':5,
   'BC':7,
   'DC':3,
   'CG':6,
   'EF':2,
   'FG':8,
   'HG':1,
   'GO':10,
   'IJ':1,
   'JK':9,
   'LK':1,
   'KO':4,
   'MN':7,
   'NO':3,
   'PO':6
}
the_graph={
   'AB':5,
   'AC':4,
   'BC':7,
   'CG':6,
   'DC':3,
   'EF':2,
   'FG':8,
   'GO':10,
   'HG':1,
   'IJ':1,
   'JK':9,
   'KO':4,
   'LK':1,
   'MN':7,
   'NO':3,
   'PO':6
}
test_dict={
'AB':2,
'AC':3,
'AF':1,
'AG':1,
#'BC':4,
#'FG':4,
#'FE':6,
#'FC':6,
#'DC':5,
'DE':3,
'CE':2,
#'EG':3
}
paper_dict={
'AB':3,
'AC':4,
#'AD':6,
#'CB':2,
'CD':2,
#'CE':4,
'CF':3,
#'CG':7,
'EB':4,
#'EF':7,
#'EH':6,
'GD':2,
#'GF':8,
#'GH':5,
'FH':3
}
paper_dict2={
'AB':3,
#'AC':4,
#'AD':6,
'CB':2,
'CD':2,
#'CE':4,
'CF':3,
#'CG':7,
'EB':4,
#'EF':7,
#'EH':6,
'GD':2,
#'GF':8,
#'GH':5,
'FH':3
}
#test={'BC': 2, 'CD': 2, 'DG': 2, 'AB': 3, 'CF': 3, 'FH': 3, 'AE': 4}
#print(isleaf(3,tree_dict))
#for i in range(index('H')+1):
#  print("  ",vertex(i),findcost(i,edgelist=test))
#print("Root= ",vertex(6)," Cost= ",findcost(6,edgelist=tree_dict))

