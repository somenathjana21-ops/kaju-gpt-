with open("corpus.txt" , "r" , encoding="utf-8") as file:
    contents = file.read()

unique = set(contents.lower().split())
print(len(unique))


"""
used to check the number of unique words
"""