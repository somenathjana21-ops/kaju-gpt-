"""Would injest line by line from corpus and add to the vocabulary limit
    1 line at a time 

"""
from pathlib import Path
from collections import Counter


def merge(ids : list[int] , pair : tuple[int,int],new_id = int) -> list[int]:
    #replace every adjacent occurrence of pair with new id 
    out = []
    i = 0
    while i < len(ids):
        if i < len(ids) - 1 and (ids[i],ids[i+1]) == pair:
            out.append(ids[i])
            i+=2
        else:
            out.append(ids[i])
            i += 1 
    return out

def train_bpe(text: str , vocab_size : int) -> dict[tuple[int,int],int]:
    """Learning pair to new id , merge rules from raw texts"""
    ids = list(text.encode("utf-8"))
    merges = {}
    for new_id in range(256 , vocab_size):
        counts = Counter(zip(ids,ids[1:]))
        if not counts: 
            break
        top_pair = max(counts,key=counts.get)
        ids = merge(ids,top_pair,new_id)
        merges[top_pair] = new_id

    return merges

def encode ( text : str , merges : dict[tuple[int,int],int]) -> list[int]:
    ids = list(text.encode("utf-8"))
    while len(ids) >= 2 :
        counts = Counter(zip(ids,ids[1:]))
        pair = min(counts,key=lambda p: merges.get(p,float("inf")))
        if pair not in merges:
            break
        ids = merge(ids,pair,merges[pair])
    return ids

corpus = (Path(__file__).resolve().parent / "corpus.txt").read_text(encoding="utf-8")
merges = train_bpe(corpus,vocab_size= 15000)

sample = "Hello World"
encoded = encode(sample,merges)
print("Merges learned : " , len(merges))
print("Encoded IDs: ", encoded )


