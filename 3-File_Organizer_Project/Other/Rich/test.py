from rich.console import Console

console = Console()
# console.print("[bold green]Downloading Model...[/bold green]")

from rich import print
# print("[red]Hello[/red]")
# console.print("[red]Red[/red]")
# console.print("[green]Green[/green]")
# console.print("[blue]Blue[/blue]")

# console.print("[bold red]Bold[/bold red]")
# console.print("[italic blue]Italic[/italic blue]")
# console.print("[underline]Underline[/underline]")
# console.print("[blink]Blink[/blink]")

# console.print(":snake:")

# from rich.table import Table

# table = Table(title="Students")

# table.add_column("Name")
# table.add_column("Age")

# table.add_row("Ali", "20")
# table.add_row("Ahmed", "21")

# console.print(table)


from rich.panel import Panel

# console.print(
#     Panel("Welcome to Rich")
# )

from rich.pretty import pprint
data = {
    "name":"Ali",
    "age":20,
    "skills":["Python","AI"]
}

# pprint(data)

# from rich.syntax import Syntax

# code = """
# def hello():
#     print("Hi")
# """

# syntax = Syntax(code, "python")

# console.print(syntax)


# from rich.markdown import Markdown

# md = Markdown("""
# # Hello

# **Bold**

# - Apple
# - Mango
# """)

# console.print(md)


# from rich.progress import track

# for i in track(range(10000000)):
#     pass

# from rich.console import Console
# import time

# console = Console()

# with console.status("Loading..."):
#     time.sleep(3)

# from rich.tree import Tree

# tree = Tree("Project")

# tree.add("src")

# tree.add("tests")

# console.print(tree)


# from rich.json import JSON

# console.print(JSON.from_data({
#     "name":"Ali",
#     "age":20
# }))


# from rich.prompt import Prompt

# name = Prompt.ask("Enter your name")


# from rich.logging import RichHandler

# import logging

# logging.basicConfig(
#     handlers=[RichHandler()]
# )

# log = logging.getLogger("rich")

# log.warning("Application started")

# class Calc:
#     @staticmethod
#     def add(a, b):
#         return a + b

# res = Calc.add(2, 3)
# print(res)

