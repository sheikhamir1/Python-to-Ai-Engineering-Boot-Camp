from pathlib import Path

# path = Path("notes.txt")
# print(path)
# print(type(path))

# project = Path("D:\Youtube\Javascipt\4-File_Organizer_Project\Other\Pathlib.MD") #Not Working
# project = Path("D:\\Youtube\\Javascipt\\4-File_Organizer_Project\\Other\\Pathlib.MD") #fix1
# project = Path("D:/Youtube/Javascipt/4-File_Organizer_Project/Other/Pathlib.MD") #fix2
project = Path(r"D:\Youtube\Javascipt\4-File_Organizer_Project\Other\Pathlib.MD") #Fix3 BEST

# file = project / "Python" / "main.py"

# print(file)

# print(Path.cwd())
# print(Path.home())

# print(path.exists())
# print(project.exists())

# folder = Path(r"D:\Youtube\Javascipt\4-File_Organizer_Project\Other")

# print(folder.is_dir())

# Path("AI_Project").mkdir()

# Path("Projects/Python/AI").mkdir(parents=True)
# Path("Notes.txt").touch()

# text = Path("Notes.txt").read_text()
# print(text)

# Path("Notes.txt").write_text("Hello World")

# for file in Path(r"D:\Youtube\Javascipt\4-File_Organizer_Project").iterdir():
#     print(file)

# for files in Path(r"D:\Youtube\Javascipt\4-File_Organizer_Project").glob("*.txt"):
#     print(files)

# for files in Path(r"D:\Youtube\Javascipt\4-File_Organizer_Project").rglob("*.py"):
#     print(files)

file = Path("notes.txt")

# print(file.name)
# print(file.suffix)
# print(file.stem)


# print(Path("Documents/report.pdf").parent)
# print(file.resolve())
# print(file.unlink())
# print(Path("/home/rohan/Documents/file.txt").parts)