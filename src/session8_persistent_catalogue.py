"""CO2 Session 8: path-copying persistent range-sum tree."""
class _Node:
    __slots__=("total","left","right")
    def __init__(self,total=0,left=None,right=None): self.total=total; self.left=left; self.right=right

class PersistentSegmentTree:
    def __init__(self,values):
        self.n=len(values); self.roots=[]
        self.roots.append(self._build(values,0,self.n-1) if self.n else None)
    def _build(self,a,l,r):
        if l==r: return _Node(a[l])
        m=(l+r)//2; x=self._build(a,l,m); y=self._build(a,m+1,r)
        return _Node(x.total+y.total,x,y)
    def update(self,version,index,value):
        if not 0<=index<self.n: raise IndexError("index out of range")
        root=self._update(self.roots[version],0,self.n-1,index,value)
        self.roots.append(root); return len(self.roots)-1
    def _update(self,node,l,r,i,value):
        if l==r: return _Node(value)
        m=(l+r)//2
        if i<=m: left=self._update(node.left,l,m,i,value); right=node.right
        else: left=node.left; right=self._update(node.right,m+1,r,i,value)
        return _Node(left.total+right.total,left,right)
    def range_sum(self,version,left,right):
        if left>right: return 0
        if not 0<=left<=right<self.n: raise IndexError("range out of bounds")
        return self._query(self.roots[version],0,self.n-1,left,right)
    def _query(self,node,l,r,ql,qr):
        if ql<=l and r<=qr: return node.total
        m=(l+r)//2; result=0
        if ql<=m: result+=self._query(node.left,l,m,ql,qr)
        if qr>m: result+=self._query(node.right,m+1,r,ql,qr)
        return result

def snapshot_copy(values,index,value):
    result=values[:]; result[index]=value; return result

def persistence_demo():
    initial=[5,8,3,6,2,7,4,1]; tree=PersistentSegmentTree(initial)
    v1=tree.update(0,2,10); v2=tree.update(v1,5,12)
    return {"versions":[{"Version":"V0","range_total":tree.range_sum(0,0,7)},
                         {"Version":"V1","range_total":tree.range_sum(v1,0,7)},
                         {"Version":"V2","range_total":tree.range_sum(v2,0,7)}],
            "old_v0_after_updates":tree.range_sum(0,0,7),
            "full_copy_example":snapshot_copy(initial,2,10),
            "shared_nodes":"Unchanged subtrees are shared; only nodes on the updated root-to-leaf path are copied."}