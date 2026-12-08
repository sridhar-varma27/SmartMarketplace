"""CO2 Session 10: suffix automaton membership (one automaton per document)."""
class _State:
    __slots__=("length","link","next")
    def __init__(self): self.length=0; self.link=-1; self.next={}
class SuffixAutomaton:
    def __init__(self,text=""):
        self.states=[_State()]; self.last=0
        for char in text: self.extend(char)
    def extend(self,char):
        cur=len(self.states); self.states.append(_State()); self.states[cur].length=self.states[self.last].length+1
        p=self.last
        while p!=-1 and char not in self.states[p].next:
            self.states[p].next[char]=cur; p=self.states[p].link
        if p==-1: self.states[cur].link=0
        else:
            q=self.states[p].next[char]
            if self.states[p].length+1==self.states[q].length: self.states[cur].link=q
            else:
                clone=len(self.states); self.states.append(_State())
                self.states[clone].length=self.states[p].length+1
                self.states[clone].next=self.states[q].next.copy()
                self.states[clone].link=self.states[q].link
                while p!=-1 and self.states[p].next.get(char)==q:
                    self.states[p].next[char]=clone; p=self.states[p].link
                self.states[q].link=self.states[cur].link=clone
        self.last=cur
    def contains(self,pattern):
        state=0
        for char in pattern:
            if char not in self.states[state].next: return False
            state=self.states[state].next[char]
        return True
class DocumentAutomata:
    def __init__(self,documents): self.documents=list(documents); self.automata=[SuffixAutomaton(x) for x in documents]
    def search(self,pattern): return [i for i,automaton in enumerate(self.automata) if automaton.contains(pattern)]
def automaton_demo():
    docs=["banana laptop","wireless mouse","banana case"]
    service=DocumentAutomata(docs)
    return {"banana_documents":service.search("banana"),"tablet_documents":service.search("tablet"),
            "state_counts":[len(a.states) for a in service.automata],
            "mapping":"Each document has its own automaton, so matches cannot cross document boundaries."}