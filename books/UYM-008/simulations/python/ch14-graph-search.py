"""Educational Dijkstra, A*, and fixed-endpoint LPA* on a small unit grid."""
from heapq import heappop, heappush
from collections import deque
from math import inf

W,H=4,3
V=tuple((x,y) for x in range(W) for y in range(H))
S,T=(0,0),(3,2)
CELLS=tuple(v for v in V if v not in (S,T))

def neighbors(v):
    x,y=v
    return tuple(u for u in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)) if u in V)

def h(v):
    return abs(v[0]-T[0])+abs(v[1]-T[1])

def edge(u,v,blocked):
    return 1 if u not in blocked and v not in blocked else inf

def bfs(blocked):
    q=deque([(S,0)]);seen={S}
    while q:
        u,g=q.popleft()
        if u==T: return g
        for v in neighbors(u):
            if v not in seen and v not in blocked:
                seen.add(v);q.append((v,g+1))
    return inf

def search(blocked,weight=1):
    g={S:0};parent={};q=[(weight*h(S),0,S)];expanded=0
    while q:
        _,d,u=heappop(q)
        if d!=g[u]: continue
        expanded+=1
        if u==T:
            path=[T]
            while path[-1]!=S: path.append(parent[path[-1]])
            return d,list(reversed(path)),expanded
        for v in neighbors(u):
            nd=d+edge(u,v,blocked)
            if nd<g.get(v,inf):
                g[v]=nd;parent[v]=u
                heappush(q,(nd+weight*h(v),nd,v))
    return inf,[],expanded

class LPA:
    def __init__(self):
        self.g=dict.fromkeys(V,inf);self.rhs=dict.fromkeys(V,inf)
        self.rhs[S]=0
        self.blocked=set()
    def update(self,u):
        if u!=S:
            self.rhs[u]=min((self.g[v]+edge(v,u,self.blocked) for v in neighbors(u)),default=inf)
    def change(self,blocked):
        delta=self.blocked^blocked
        self.blocked=set(blocked)
        affected=delta|{v for u in delta for v in neighbors(u)}
        for v in affected: self.update(v)
    def key(self,v):
        m=min(self.g[v],self.rhs[v])
        return (m+h(v),m)
    def compute(self):
        expanded=0
        while True:
            queue=[v for v in V if self.g[v]!=self.rhs[v]]
            u=min(queue,key=self.key) if queue else None
            if (u is None or self.key(u)>=self.key(T)) and self.g[T]==self.rhs[T]:
                return self.g[T],expanded
            if u is None: raise AssertionError("missing inconsistent target")
            expanded+=1
            if self.g[u]>self.rhs[u]:
                self.g[u]=self.rhs[u]
            else:
                self.g[u]=inf;self.update(u)
            for v in neighbors(u): self.update(v)

def validate(path,cost,blocked):
    if cost==inf: return path==[]
    return (path[0]==S and path[-1]==T and len(path)-1==cost and
            all(v not in blocked for v in path) and
            all(v in neighbors(u) for u,v in zip(path,path[1:])))

def main():
    lpa=LPA();totals=[0,0,0];reachable=0
    for i in range(1<<len(CELLS)):
        mask=i^(i>>1)
        blocked={v for j,v in enumerate(CELLS) if mask&(1<<j)}
        reference=bfs(blocked)
        for j,w in enumerate((0,1)):
            d,path,n=search(blocked,w)
            assert d==reference and validate(path,d,blocked)
            totals[j]+=n
        lpa.change(blocked)
        d,n=lpa.compute()
        assert d==reference
        totals[2]+=n
        reachable+=reference<inf
        weighted,path,_=search(blocked,2)
        assert validate(path,weighted,blocked)
        assert (weighted==inf if reference==inf else weighted<=2*reference)
    print("PASS: 1024 maps; Dijkstra/A*/LPA*/Weighted A*")
    print("Reachable",reachable,"expansions Dijkstra/A*/LPA*",totals)
if __name__=="__main__": main()
