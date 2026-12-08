"""CO2 Session 12: Mo's algorithm and square-root block queries."""
from math import isqrt
def mo_distinct(values,queries):
    n=len(values); block=max(1,isqrt(max(1,n)))
    ordered=sorted(enumerate(queries),key=lambda item:(item[1][0]//block,
                    item[1][1] if (item[1][0]//block)%2==0 else -item[1][1]))
    freq={}; current_l=0; current_r=-1; distinct=0; moves=0; answers=[0]*len(queries)
    def add(x):
        nonlocal distinct
        freq[x]=freq.get(x,0)+1
        if freq[x]==1: distinct+=1
    def remove(x):
        nonlocal distinct
        freq[x]-=1
        if freq[x]==0: distinct-=1
    for original,(left,right) in ordered:
        if not 0<=left<=right<n: raise IndexError("query out of bounds")
        while current_l>left: current_l-=1; add(values[current_l]); moves+=1
        while current_r<right: current_r+=1; add(values[current_r]); moves+=1
        while current_l<left: remove(values[current_l]); current_l+=1; moves+=1
        while current_r>right: remove(values[current_r]); current_r-=1; moves+=1
        answers[original]=distinct
    return answers,moves
def block_distinct(values,left,right):
    if left>right: return 0
    if not 0<=left<=right<len(values): raise IndexError("query out of bounds")
    width=max(1,isqrt(len(values))); result=set()
    while left<=right and left%width: result.add(values[left]); left+=1
    while left+width-1<=right:
        result.update(values[left:left+width]); left+=width
    while left<=right: result.add(values[left]); left+=1
    return len(result)
def offline_demo():
    events=["P1","P2","P1","P3","P4","P2","P2","P5","P1","P3"]
    queries=[(0,4),(2,7),(1,8),(5,9),(0,9)]
    mo,moves=mo_distinct(events,queries)
    naive=[len(set(events[l:r+1])) for l,r in queries]
    blocks=[block_distinct(events,l,r) for l,r in queries]
    return {"events":events,"queries":queries,"naive":naive,"mo":mo,"block":blocks,
            "mo_window_moves":moves,"correct":mo==naive==blocks}