"""splits corpus.txt into different files for easier data flow"""
from pathlib import Path
import os



def split(input_path = "corpus.txt",n = 10 , prefix = "corpus_part"):
    project_root = os.path.dirname(os.path.abspath(__file__))

    Path("corpus_splits").mkdir(parents=True , exist_ok=True)
    target_directory = Path("corpus_splits/")
    os.chdir(target_directory)
    for i in range(1,n+1):
        with open(f"{prefix}_{i}.txt" , "w" , encoding="utf-8"):
            pass
    os.chdir(project_root)
    
    with open(input_path,"r",encoding="utf-8") as src:
        for i , line in enumerate(src):
            with open("corpus_splits/"f"{prefix}_{i%n}.txt","a",encoding="utf-8") as out:
                out.write(line)



            

    


split()    

