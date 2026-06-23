"""run.py: adapted from https://pytorch.org/tutorials/intermediate/dist_tuto.html"""
#!/usr/bin/env python
import os
import torch
import torch.distributed as dist
from torch.multiprocessing import Process
import argparse
import torch.nn as nn
import torch.nn.functional as F
import torch.optim as optim
import numpy as np
import math
import csv
import copy
import logging
import time
from time import sleep
from hashlib import sha256

totaltime=0
starttime=0
endtime=0



from math import ceil
from random import Random
from torch.autograd import Variable
from torchvision import datasets, transforms

class Partition(object):
    """ Dataset-like object, but only access a subset of it. """

    def __init__(self, data, index):
        self.data = data
        self.index = index

    def __len__(self):
        return len(self.index)

    def __getitem__(self, index):
        data_idx = self.index[index]
        return self.data[data_idx]


class DataPartitioner(object):
    """ Partitions a dataset into different chuncks. """

    def __init__(self, data, sizes=[0.7, 0.2, 0.1], seed=1234):
        self.data = data
        self.partitions = []
        rng = Random()
        rng.seed(seed)
        data_len = len(data)
        indexes = [x for x in range(0, data_len)]
        rng.shuffle(indexes)

        for frac in sizes:
            part_len = int(frac * data_len)
            self.partitions.append(indexes[0:part_len])
            indexes = indexes[part_len:]

    def use(self, partition):
        return Partition(self.data, self.partitions[partition])


class Net(nn.Module):
    """ Network architecture. """
    def __init__(self):
        super(Net, self).__init__()
        self.conv1 = nn.Conv2d(1, 10, kernel_size=5)
        self.conv2 = nn.Conv2d(10, 20, kernel_size=5)
        self.conv2_drop = nn.Dropout2d()
        self.fc1 = nn.Linear(320, 50)
        self.fc2 = nn.Linear(50, 10)
        self.mybuf=[]
        self.splitbuf=[]
#        self.secret=float(0)
        self.aux=dict(isleaf=False,partner=0,adder=False,key="1234567890")
    def forward(self, x):
        x = F.relu(F.max_pool2d(self.conv1(x), 2))
        x = F.relu(F.max_pool2d(self.conv2_drop(self.conv2(x)), 2))
        x = x.view(-1, 320)
        x = F.relu(self.fc1(x))
        x = F.dropout(x, training=self.training)
        x = self.fc2(x)
        return F.log_softmax(x, dim=1)


def partition_dataset():
    """ Partitioning MNIST """
    dataset = datasets.MNIST(
        './data',
        train=True,
        download=True,
        transform=transforms.Compose([
            transforms.ToTensor(),
            transforms.Normalize((0.1307, ), (0.3081, ))
        ]))
    size = dist.get_world_size()
    bsz = 128 // size
#    partition_sizes = [1.0 / size for _ in range(size)]
    with open('partition_sizes', newline='') as csvfile1:
        partition_sizes = list(csv.reader(csvfile1))
    partition_sizes=[float(partition_sizes[0][i]) for i in range(size)]    
    partition = DataPartitioner(dataset, partition_sizes)
    partition = partition.use(dist.get_rank())
    train_set = torch.utils.data.DataLoader(
        partition, batch_size=bsz, shuffle=True)
    return train_set, bsz

def basic_average_gradients(model):
    """ Gradient averaging using Binomial Tree. """
#    print("Using DFL")
    global totaltime, starttime, endtime
    size = dist.get_world_size()
    rank = dist.get_rank()
    with open('layout-up', newline='') as csvfile1:
        btreedata1 = list(csv.reader(csvfile1))
    with open('layout-down', newline='') as csvfile2:
        btreedata2 = list(csv.reader(csvfile2))
    bytes_sent=0
    messages_sent=0
    for param in model.parameters():
#        if type(param) is torch.Tensor:
            model.mybuf=copy.deepcopy(param.grad.data)
#            model.testbuf=torch.tensor(np.zeros(1))
            #Tree Upward
#           for i in range(int(math.log2(size))):
#           for i in range(len(btreedata)):
            endtime=time.time()
            totaltime+=(endtime-starttime)
            for currentrow in btreedata1:
                         if int(currentrow[0]) == rank:
                           dist.send(tensor=param.grad.data,dst=int(currentrow[1]))
                           bytes_sent += param.grad.data.nelement() * param.grad.data.element_size()
                           messages_sent += 1
                         elif int(currentrow[1]) == rank:
                           dist.recv(tensor=model.mybuf,src=int(currentrow[0]))
                           param.grad.data+=model.mybuf

#Tree Downward

            for currentrow in btreedata2:
                        if int(currentrow[0]) == rank:
                           dist.send(tensor=param.grad.data,dst=int(currentrow[1]))
                           bytes_sent += param.grad.data.nelement() * param.grad.data.element_size()
                           messages_sent += 1

                        elif int(currentrow[1]) == rank:
                           dist.recv(tensor=model.mybuf,src=int(currentrow[0]))
                           param.grad.data=model.mybuf
#           dist.all_reduce(param.grad.data, op=dist.reduce_op.SUM, group=0)
            starttime=time.time()
            param.grad.data /= size
    return bytes_sent,messages_sent        

nextadjustment=None

def getnextadjustment(key):
    newstring=key
    while True:
        newstring=str(int(sha256(newstring.encode('utf-8')).hexdigest(),16))
        strlength=len(newstring)
        for i in range(strlength-4):
#           yield newstring[i:i+4]
#            yield '0.'+newstring[i:i+4]
            yield '0.'+newstring[i:i+4]
        newstring=newstring[strlength-4:strlength]
          

    
def set_leaf_pair_adder(rank, size, model):
    with open('layout-up', newline='') as csvfile1:
        btreedata1 = list(csv.reader(csvfile1))
    edge_dest=[currentrow[1] for currentrow in btreedata1]
    if str(rank) not in edge_dest:
        model.aux["isleaf"]=True
        if rank % 4 == 0:           
           model.aux["adder"]=True
           model.aux["partner"] = rank + 2
        else:
           model.aux["adder"]=False   
           model.aux["partner"] = rank - 2        
    else:
        model.aux["isleaf"]=False    
            

def my_average_gradients(model):
    """ Gradient averaging using Binomial Tree with SS """
#    print("Using DFL")
    global comp_cost
    #comp_cost=[2,1,1,1,2,4]    
    #comp_cost=[2,1,1,1, 2,4,1,2, 12,3,1,2, 8,9,5,8]
    comp_cost=[0 for i in range(16)]
    #transmission_rate=1000000
    transmission_rate=112837381
    size = dist.get_world_size()
    rank = dist.get_rank()
    with open('layout-up', newline='') as csvfile1:
        btreedata1 = list(csv.reader(csvfile1))
    with open('layout-down', newline='') as csvfile2:
        btreedata2 = list(csv.reader(csvfile2))
    totaltime=0
    # bytes_sent=0
    # messages_sent=0
    # total_time_to_receive=0
    # global nextadjustment
    # for_param_iteration=0
    # weighted_time_of_children={}
    # cumulative_actual_recv_time=0
    for param in model.parameters():
         # for_param_iteration += 1
#        if type(param) is torch.Tensor:
            dist.barrier()
            paramstarttime=time.time()
            model.mybuf=copy.deepcopy(param.grad.data)
#            model.testbuf=torch.tensor(np.zeros(1))
#            additive = model.secret
            paramendtime=0
#Tree Upward
#           for i in range(int(math.log2(size))):
#           for i in range(len(btreedata)):
            for currentrow in btreedata1:                         
                         if int(currentrow[0]) == rank:
                           paramendtime=time.time()
                           paramtime = (paramendtime - paramstarttime)
                           if paramtime<comp_cost[rank]:
                               time.sleep(comp_cost[rank]-paramtime)
                               paramtime=comp_cost[rank]
                      
                           time.sleep(int(currentrow[2]))
                           #paramtime-=int(currentrow[2])
                           dist.send(tensor=param.grad.data,dst=int(currentrow[1]))
                        #    bytes_sent += param.grad.data.nelement() * param.grad.data.element_size()
                           #bytes_sent += int(currentrow[2])
                           #sleep(float(currentrow[2])*0.001)
                        #    messages_sent += 1
                           
                         elif int(currentrow[1]) == rank:
                           
                        #    bytes = param.grad.data.nelement() * param.grad.data.element_size()
                           #receving_start=time.time()
                        #    rcv_start=time.time()
                           time.sleep(int(currentrow[2]))
                           dist.recv(tensor=model.mybuf,src=int(currentrow[0]))
                        #    rcv_end=time.time()
                        #    actual_recv_time=rcv_end-rcv_start
                        #    cumulative_actual_recv_time += actual_recv_time
                           #sleep(float(currentrow[2])*0.001)
                           #receving_end=time.time()
                           #time_to_receive=(receving_end-receving_start)
                           
                        #    time_to_receive=bytes/transmission_rate
                        #    weighted_time=time_to_receive*float(currentrow[2])
                        #    weighted_time_of_children[str(for_param_iteration)+currentrow[0]]=weighted_time
                        #    total_time_to_receive+=weighted_time

                           param.grad.data+=model.mybuf

#Tree Downward

#             for currentrow in btreedata2:
#                         if int(currentrow[0]) == rank:
#                            dist.send(tensor=param.grad.data,dst=int(currentrow[1]))
#                            bytes_sent += param.grad.data.nelement() * param.grad.data.element_size()
#                            messages_sent += 1
#                         elif int(currentrow[1]) == rank:
#                            dist.recv(tensor=model.mybuf,src=int(currentrow[0]))
#                            param.grad.data=model.mybuf
# #           dist.all_reduce(param.grad.data, op=dist.reduce_op.SUM, group=0)
            param.grad.data /= size
            #break
            if paramendtime==0:
                paramendtime = time.time()
                #paramendtime += comptime[rank]
                paramtime = (paramendtime - paramstarttime)
                if paramtime<comp_cost[rank]:
                    paramtime=comp_cost[rank]
            totaltime+=paramtime
    return totaltime
#def run(rank, size):
#   """ Distributed function to be implemented later. """
#   print("Rank = ", rank)
def run(rank, size, epochs, K, averager, runid):
    """ Distributed Synchronous SGD Example """
    torch.manual_seed(1234)
    train_set, bsz = partition_dataset()
    model = Net()
    model = model
#    model = model.cuda(rank)
    optimizer = optim.SGD(model.parameters(), lr=0.01, momentum=0.5)

    num_batches = ceil(len(train_set.dataset) / float(bsz))

    LOG_FILE = "/logs/"+str(size)+"-"+averager+"-"+str(epochs)+"-"+str(runid)
    logging.basicConfig(filename=LOG_FILE, format='%(asctime)s %(message)s', level=logging.INFO, datefmt='%Y-%m-%d_%H-%M-%S')
    global endtime
    global comptime

    endtime=0
    starttime = time.time()
    
    global nextadjustment
    
            
    
    # total_bytes=0
    # total_messgaes=0
    # total_time_to_receive=0
    # totalruntime=0
    # total_cum_act_recv_time=0
    # runstarttime=time.time()
    epochtime=0
    for epoch in range(epochs):
        epoch_loss = 0.0
        skip=0
        for data, target in train_set:
            data, target = Variable(data), Variable(target)
#            data, target = Variable(data.cuda(rank)), Variable(target.cuda(rank))
            optimizer.zero_grad()
            output = model(data)
            loss = F.nll_loss(output, target)
            epoch_loss += loss
            loss.backward()
            skip += 1
            if (skip % K) == 0:
               if averager == "DFLBASIC":
                  bytes_sent,messages_sent=basic_average_gradients(model)
                  total_bytes += bytes_sent
                  total_messgaes += messages_sent
               elif averager == "DFLMSS":
                  #bytes_sent,messages_sent,time_to_receive,children_times,cum_act_recv_time=my_average_gradients(model)
                  epochtime+=my_average_gradients(model)        
                #   total_bytes += bytes_sent
                #   total_messgaes += messages_sent
                #   total_time_to_receive += time_to_receive
                #   total_cum_act_recv_time += cum_act_recv_time
               break   
            optimizer.step()
            
        # print('Rank ',
        #     dist.get_rank(), ', epoch ', epoch, ': ',
        #     epoch_loss / num_batches)
        # runendtime=time.time()
        # totalruntime+=runendtime-runstarttime
        # totalruntime-=total_cum_act_recv_time
        logging.info(f"Rank,{rank},epoch,{epoch},{epoch_loss/num_batches:.4f}")
        # runstarttime=time.time()
    #print(totaltime)
    # runendtime=time.time()
    # totalruntime+=runendtime-runstarttime
    logging.info(f"Rank,{rank},TIME,{epochtime:.4f}")    



def init_processes(rank, size, epochs, K, averager, runid, fn, backend='gloo'):
   """ Initialize the distributed environment. """
   dist.init_process_group(backend, rank=rank, world_size=size)
   fn(rank, size, epochs, K, averager, runid)

if __name__ == "__main__":
#    rank=int(os.environ['LOCAL_RANK'])
    os.environ['GLOO_SOCKET_IFNAME']="eth0"
    os.environ['MASTER_ADDR'] = 'n0'
    os.environ['MASTER_PORT'] = '12321'    
#    rank=1
#    size=3
    parser = argparse.ArgumentParser()
    parser.add_argument("--rank", type=int)
    parser.add_argument("--size", type=int)
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--averager", type=str)
    parser.add_argument("--K", type=int)
    parser.add_argument("--runid", type=str)
    args = parser.parse_args()
    rank = int(args.rank)
    size = int(args.size)
    epochs = int(args.epochs)
    averager = args.averager
    K = int(args.K)
    runid = args.runid
    init_processes(rank, size, epochs, K, averager, runid, run)
