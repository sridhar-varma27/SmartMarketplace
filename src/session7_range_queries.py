"""CO2 Session 7: Fenwick trees and lazy segment trees."""
class FenwickTree:
    def __init__(self, values):
        self.n=len(values); self.tree=[0]*(self.n+1)
        for i,value in enumerate(values): self.add(i,value)
    def add(self,index,delta):
        if not 0<=index<self.n: raise IndexError("index out of range")
        i=index+1
        while i<=self.n: self.tree[i]+=delta; i+=i&-i
    def prefix_sum(self,end):
        """Sum values in [0, end); end may be 0 or n."""
        if not 0<=end<=self.n: raise IndexError("end out of range")
        total=0; i=end
        while i: total+=self.tree[i]; i-=i&-i
        return total
    def range_sum(self,left,right):
        """Inclusive range [left, right]; empty ranges return zero."""
        if left>right:
            if 0<=left<=self.n and -1<=right<self.n: return 0
            raise IndexError("range out of bounds")
        if not 0<=left<=right<self.n: raise IndexError("range out of bounds")
        return self.prefix_sum(right+1)-self.prefix_sum(left)

class LazySegmentTree:
    def __init__(self,values):
        self.n=len(values); size=max(1,4*self.n)
        self.tree=[0]*size; self.lazy=[0]*size
        if self.n: self._build(1,0,self.n-1,values)
    def _build(self,node,left,right,values):
        if left==right: self.tree[node]=values[left]; return
        mid=(left+right)//2
        self._build(node*2,left,mid,values); self._build(node*2+1,mid+1,right,values)
        self.tree[node]=self.tree[node*2]+self.tree[node*2+1]
    def _apply(self,node,left,right,delta):
        self.tree[node]+=delta*(right-left+1); self.lazy[node]+=delta
    def _push(self,node,left,right):
        if self.lazy[node] and left!=right:
            mid=(left+right)//2; delta=self.lazy[node]
            self._apply(node*2,left,mid,delta); self._apply(node*2+1,mid+1,right,delta)
            self.lazy[node]=0
    def range_add(self,left,right,delta):
        if left>right: return
        if not self.n or not 0<=left<=right<self.n: raise IndexError("range out of bounds")
        self._add(1,0,self.n-1,left,right,delta)
    def _add(self,node,lo,hi,left,right,delta):
        if left<=lo and hi<=right: self._apply(node,lo,hi,delta); return
        self._push(node,lo,hi); mid=(lo+hi)//2
        if left<=mid: self._add(node*2,lo,mid,left,right,delta)
        if right>mid: self._add(node*2+1,mid+1,hi,left,right,delta)
        self.tree[node]=self.tree[node*2]+self.tree[node*2+1]
    def range_sum(self,left,right):
        if left>right: return 0
        if not self.n or not 0<=left<=right<self.n: raise IndexError("range out of bounds")
        return self._sum(1,0,self.n-1,left,right)
    def _sum(self,node,lo,hi,left,right):
        if left<=lo and hi<=right: return self.tree[node]
        self._push(node,lo,hi); mid=(lo+hi)//2; total=0
        if left<=mid: total+=self._sum(node*2,lo,mid,left,right)
        if right>mid: total+=self._sum(node*2+1,mid+1,hi,left,right)
        return total

def run_range_oracle():
    values=[3,1,4,1,5,9,2,6]; naive=values[:]
    bit=FenwickTree(values); seg=LazySegmentTree(values)
    checks=[]
    for left,right in [(0,0),(0,7),(2,5),(4,4),(3,6)]:
        expected=sum(naive[left:right+1])
        checks.append({"Range":f"[{left}, {right}]","Expected":expected,
                       "Fenwick":bit.range_sum(left,right),"Segment tree":seg.range_sum(left,right)})
    seg.range_add(1,4,3)
    for i in range(1,5): naive[i]+=3; bit.add(i,3)
    seg.range_add(3,7,-2)
    for i in range(3,8): naive[i]-=2; bit.add(i,-2)
    checks.append({"Range":"after overlapping updates [0, 7]","Expected":sum(naive),
                   "Fenwick":bit.range_sum(0,7),"Segment tree":seg.range_sum(0,7)})
    return checks