"""CO2 Session 9: suffix array and LCP substring adapter.
Suffix ordering here uses Python's direct sorted-suffix construction for clarity;
DC3 is treated as the supplied/guided construction trace in the class activity.
"""
def build_suffix_array(text):
    return sorted(range(len(text)),key=lambda i:text[i:])
def build_lcp(text,sa):
    rank=[0]*len(sa)
    for r,pos in enumerate(sa): rank[pos]=r
    lcp=[0]*len(sa); height=0
    for i in range(len(text)):
        r=rank[i]
        if r==0: height=0; continue
        j=sa[r-1]
        while i+height<len(text) and j+height<len(text) and text[i+height]==text[j+height]: height+=1
        lcp[r]=height
        if height: height-=1
    return lcp
class DocumentSuffixIndex:
    def __init__(self,documents):
        self.documents=list(documents); self.separator="\0"
        if any(self.separator in d for d in self.documents): raise ValueError("reserved separator in document")
        self.text=self.separator.join(self.documents)+self.separator
        self.sa=build_suffix_array(self.text); self.lcp=build_lcp(self.text,self.sa)
        self.starts=[]; offset=0
        for doc in self.documents: self.starts.append(offset); offset+=len(doc)+1
    def search(self,pattern):
        if not pattern: return []
        found=[]
        for pos in self.sa:
            if self.text.startswith(pattern,pos):
                doc_id=next((i for i,start in enumerate(self.starts)
                             if start<=pos<start+len(self.documents[i])),None)
                if doc_id is not None and pos+len(pattern)<=self.starts[doc_id]+len(self.documents[doc_id]):
                    found.append({"document":doc_id,"offset":pos-self.starts[doc_id]})
        return sorted(found,key=lambda x:(x["document"],x["offset"]))
def suffix_demo():
    docs=["wireless laptop for study","wireless mouse accessory","laptop for programming"]
    index=DocumentSuffixIndex(docs)
    return {"suffix_array":index.sa,"lcp":index.lcp,
            "present":index.search("laptop"),"absent":index.search("tablet"),
            "separator_crossing":index.search("study\0wireless")}