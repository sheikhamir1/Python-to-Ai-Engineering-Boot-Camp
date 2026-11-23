# import sys

# name = sys.argv[1]
# print(f"Hello {name}")


# import click

# @click.command()
# @click.argument("name")
# def hello(name):
#     click.echo(f"Hello {name}")

# hello()

# import click

# print(click.__version__)


import click

# @click.command()
# @click.argument("fname")
# @click.argument("lname")
# def hello(fname, lname):
#     click.echo(f"Hello {fname} {lname}")

# hello()

# @click.command()
# @click.option(
#     "--name", "-n", 
#     default="Guest",
#     help= "User name")
# @click.option("--age", type=int)
# @click.option("--debug", is_flag=True)
# @click.option(
#     "--color",
#     type=click.Choice(
#         ["red","green","blue"]
#     )
# )
# def hello(name, age, debug, color):
#     click.echo(f'Hello {name}, You are {age} Years Old!')
#     click.echo(f"Debugging Mode {debug}")
#     click.echo(f"Color Mode {color}")

# hello()


# @click.command()
# def hello():
#     name = click.prompt("Your name")
#     password = click.prompt(
#     "Password",
#     hide_input=True
# )
#     click.echo(f"Hello {name}")
#     click.echo(f"Password: {password}")
# hello()


