
"""
BPE Tokenizer
Pure Python implementation
Training corpus: corpus_part1 ... corpus_part10
Output: tokenizer.json
"""

import json
import unicodedata
from pathlib import Path




base_dir = Path(__file__).resolve().parent

n = 10
target_vocab_size = 8000

output_file = base_dir / "tokenizer.json"


def ingestion():

    words = []

    for i in range(0, n + 1):

        file_path = base_dir /"corpus_splits"/ f"corpus_part_{i}.txt"

        if not file_path.exists():
            raise FileNotFoundError(file_path)

        with open(file_path, "r", encoding="utf-8") as src:

            for line in src:

                line = unicodedata.normalize("NFKD", line)

                # split line into words
                for word in line.split():

                    words.append(list(word))

    return words



def get_pairs(words):

    pairs = {}

    for word in words:

        for i in range(len(word) - 1):

            pair = (word[i], word[i + 1])

            if pair in pairs:
                pairs[pair] += 1

            else:
                pairs[pair] = 1

    return pairs




def merge_pairs(words, pair):

    new_words = []

    for word in words:

        new_word = []
        i = 0

        while i < len(word):

            if (
                i < len(word) - 1
                and word[i] == pair[0]
                and word[i + 1] == pair[1]
            ):

                new_word.append(word[i] + word[i + 1])
                i += 2

            else:

                new_word.append(word[i])
                i += 1

        new_words.append(new_word)

    return new_words




def train_bpe(words, target=target_vocab_size):

    #original vocab
    vocab = []

    for word in words:

        for char in word:

            if char not in vocab:
                vocab.append(char)

    merges = []

    step = 0

    while len(vocab) < target:

        pairs = get_pairs(words)

        if not pairs:
            break

        # most frequent pair
        best_pair = max(pairs, key=pairs.get)

        # perform merge
        words = merge_pairs(words, best_pair)

        merges.append(best_pair)

        # addnewly created token to vocabulary
        new_token = best_pair[0] + best_pair[1]

        if new_token not in vocab:
            vocab.append(new_token)

        step += 1

        print(
            f"Merge {step}/{target - len(vocab) + step}: "
            f"{best_pair} | Frequency: {pairs[best_pair]}"
        )

    return vocab, merges




def saving(vocab, merges):

    token_to_id = {}

    for idx, token in enumerate(vocab):
        token_to_id[token] = idx

    tokenizer_data = {

        "version": 1,

        "normalization": "NFKD",

        "vocab_size": len(vocab),

        "tokens": vocab,

        "token_to_id": token_to_id,

        "merges": [
            [pair[0], pair[1]]
            for pair in merges
        ]

    }

    with open(output_file, "w", encoding="utf-8") as dest:

        json.dump(
            tokenizer_data,
            dest,
            ensure_ascii=False,
            indent=4
        )

    print("\nTokenizer saved successfully!")
    print("Vocabulary size:", len(vocab))
    print("Merge operations:", len(merges))
    print("Output:", output_file)




def loading():

    with open(output_file, "r", encoding="utf-8") as src:

        tokenizer_data = json.load(src)

    return tokenizer_data




def encode(text, tokenizer_data):

    text = unicodedata.normalize("NFKD", text)

    token_to_id = tokenizer_data["token_to_id"]

    merges = tokenizer_data["merges"]

    encoded_words = []

    for word in text.split():

        tokens = list(word)

        # application
        for pair in merges:

            tokens = merge_pairs([tokens], pair=tuple(pair))[0]

        # Convert tokens into IDs
        ids = []

        for token in tokens:

            if token not in token_to_id:
                raise ValueError(
                    f"Unknown token: {token!r}. "
                    "This character was not in the training vocabulary."
                )

            ids.append(token_to_id[token])

        encoded_words.append(ids)

    return encoded_words



def decode(encoded_words, tokenizer_data):

    vocab = tokenizer_data["tokens"]

    decoded_words = []

    for word_ids in encoded_words:

        word = ""

        for token_id in word_ids:

            word += vocab[token_id]

        decoded_words.append(word)

    return " ".join(decoded_words)



if __name__ == "__main__":

    print("Starting corpus ingestion...")

    corpus = ingestion()

    print("Total words:", len(corpus))

    print("\nStarting BPE training...")

    #vocab, merges = train_bpe(corpus)

    print("\nSaving tokenizer...")

    #saving(vocab, merges)

    # test
    tokenizer = loading()

    sample = "scientific language model"

    encoded = encode(sample, tokenizer)

    decoded = decode(encoded, tokenizer)

    print("Original:", sample)
    print("Encoded:", encoded)
    print("Decoded:", decoded)
