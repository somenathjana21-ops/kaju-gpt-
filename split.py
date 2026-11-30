"""splits corpus.txt into different files for easier data flow"""
from pathlib import Path
from contextlib import ExitStack




def split(input_path = "corpus.txt" , n = 10 , prefix = "corpus_part"):
    project_root = Path(__file__).resolve().parent
    input_path = project_root / input_path

    output_dir = project_root/"corpus_splits"
    output_dir.mkdir(parents=True,exist_ok=True)
    with ExitStack() as stack:
        files = [
            stack.enter_context(
                open(output_dir/f"{prefix}_{i}.txt" , "w", encoding = "utf-8")

            )
            for i in range( 1 , n+ 1)
        ]
        with open( input_path ,"r",encoding="utf-8") as src:
            for i , line in enumerate(src):
                files[i% n ].write(line)

    
if __name__ == "__main__":
    split()    
#all tested and working

