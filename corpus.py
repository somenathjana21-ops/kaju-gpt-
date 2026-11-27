"""File would be used to append the text files
"""
from pathlib import Path

source_dir = Path("./cleaned")
output_file = Path("corpus.text")

text_files = sorted(source_dir.glob("*.txt"))

with output_file.open("w",encoding="utf-8") as outfile:
    for item in text_files:

        if item.is_file() and item.resolve() != output_file.resolve():
            content = item.read_text(encoding = "utf-8")
            outfile.write(content)

            if not content.endswith("\n"):
                outfile.write("\n")


