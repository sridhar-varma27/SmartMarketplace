"""CO2 Session 11: heavy-light decomposition and safe forest moves."""
class HeavyLightDecomposition:
    def __init__(self,adjacency,values,root=0):
        self.g=adjacency; self.values=values; self.n=len(values); self.parent=[-1]*self.n
        self.depth=[0]*self.n; self.size=[1]*self.n; self.heavy=[-1]*self.n
        self.head=[0]*self.n; self.pos=[0]*self.n; self.base=[0]*self.n; self._timer=0
        self._dfs(root,-1); self._decompose(root,root)
        self.seg=[0]*(4*self.n)
        if self.n: self._build(1,0,self.n-1)
    def _dfs(self,u,p):
        self.parent[u]=p; best=0
        for v in self.g[u]:
            if v==p: continue
            self.depth[v]=self.depth[u]+1; self._dfs(v,u); self.size[u]+=self.size[v]
            if self.size[v]>best: best=self.size[v]; self.heavy[u]=v
    def _decompose(self,u,h):
        self.head[u]=h; self.pos[u]=self._timer; self.base[self._timer]=self.values[u]; self._timer+=1
        if self.heavy[u]!=-1: self._decompose(self.heavy[u],h)
        for v in self.g[u]:
            if v!=self.parent[u] and v!=self.heavy[u]: self._decompose(v,v)
    def _build(self,k,l,r):
        if l==r: self.seg[k]=self.base[l]; return
        m=(l+r)//2; self._build(k*2,l,m); self._build(k*2+1,m+1,r); self.seg[k]=self.seg[k*2]+self.seg[k*2+1]
    def _sum(self,k,l,r,a,b):
        if a<=l and r<=b: return self.seg[k]
        m=(l+r)//2; out=0
        if a<=m: out+=self._sum(k*2,l,m,a,b)
        if b>m: out+=self._sum(k*2+1,m+1,r,a,b)
        return out
    def path_sum(self,u,v):
        total=0
        while self.head[u]!=self.head[v]:
            if self.depth[self.head[u]]<self.depth[self.head[v]]: u,v=v,u
            h=self.head[u]; total+=self._sum(1,0,self.n-1,self.pos[h],self.pos[u]); u=self.parent[h]
        if self.depth[u]>self.depth[v]: u,v=v,u
        return total+self._sum(1,0,self.n-1,self.pos[u],self.pos[v])

class DynamicForest:
    """Cycle-safe link/cut demonstration; the syllabus' link-cut tree is a guided trace."""
    def __init__(self,n): self.g=[set() for _ in range(n)]
    def connected(self,a,b):
        seen={a}; stack=[a]
        while stack:
            u=stack.pop()
            if u==b: return True
            for v in self.g[u]:
                if v not in seen: seen.add(v); stack.append(v)
        return False
    def link(self,a,b):
        if a==b or self.connected(a,b): return False
        self.g[a].add(b); self.g[b].add(a); return True
    def cut(self,a,b):
        if b not in self.g[a]: return False
        self.g[a].remove(b); self.g[b].remove(a); return True
def category_demo():
    g=[[1,2],[0,3,4],[0,5],[1],[1],[2]]
    hld=HeavyLightDecomposition(g,[10,5,7,2,3,4])
    forest=DynamicForest(4); first=forest.link(0,1); second=forest.link(1,2); cycle=forest.link(2,0)
    return {"path_3_to_5":hld.path_sum(3,5),"link_results":[first,second,cycle],
            "cycle_move_rejected":not cycle,"static_note":"HLD must be rebuilt if category topology changes."}