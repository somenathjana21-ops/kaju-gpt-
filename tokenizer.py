"""Would injest line by line from corpus and add to the vocabulary limit
    1 line at a time 

"""
from pathlib import Path
from collections import Counter
import json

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

def decode(ids:list[int] , vocab : dict[int,bytes]) -> str:
    raw_bytes = b"".join(vocab[i] for i in ids)
    return raw_bytes.decode("utf-8",errors = "replace")

def save_merges(merges:dict[tuple[int,int],int],path: Path) -> None: #converting to strings for json
    data = {f"{a},{b}": new_id for (a,b) , new_id in merges.items()}
    path.write_text(json.dumps(data,indent = 2 ), encoding="utf-8")

def load_tokenizer(path: Path)->tuple[dict[tuple[int, int], int], dict[int, bytes]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    merges = {}
    vocab = {i: bytes ([i]) for i in range(256)}
    
    for pair_str , new_id in sorted(raw.items(),key = lambda x : x[1]):
        a,b = map(int,pair_str(","))
        merges[(a,b)] = new_id
        vocab[new_id] = vocab[a] + vocab[b]
    return merges , vocab




if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent
    corpus_path = base_dir / "corpus.txt"
    merges_path = base_dir / "merges.json"

    corpus = corpus_path.read_text(encoding="utf-8")
    merges = train_bpe(corpus,vocab_size = 4096)
    save_merges(merges,merges_path)
    print(f"Saved {len(merges)} merges to {merges_path}")

    #verfications
    loaded_merges , vocab = load_tokenizer(merges_path)
    sample = "Testing tokenizer verification"
    encoded = encode(sample,loaded_merges)
    decoded = decode(encoded,vocab)
    assert decoded == sample , "Verification mismat "
    print("Passed" , encoded)

    
