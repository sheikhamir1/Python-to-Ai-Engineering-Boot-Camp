"""
Terminal File Organizer - CLI Entry Point

A powerful command-line tool for organizing cluttered directories.
"""

# pip list --format=freeze > requirements.txt

from pathlib import Path
import click
from rich.console import Console

from organizer import FileOrganizer
from utils import setup_logging

console = Console()


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """
    Terminal File Organizer - Organize your files with ease!
    
    This tool helps you organize cluttered directories by sorting files
    into categories based on their extensions or creation dates.
    """
    pass


@cli.command()
@click.argument(
    'target_dir',
    type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path),
    default='.',
)
@click.option(
    '-d','--dry-run',
    is_flag=True,
    help='Preview changes without executing them.'
)
@click.option(
    '-c', '--copy',
    is_flag=True,
    help='Copy files instead of moving them.'
)
@click.option(
    '-b', '--by-date',
    is_flag=True,
    help='Organize by creation date (YYYY-MM) instead of extension.'
)
@click.option(
    '-r', '--recursive',
    is_flag=True,
    help='Process files in subdirectories recursively.'
)

def organize(target_dir:Path, dry_run:bool , copy:bool , by_date:bool, recursive:bool):
    """
    Organize files in TARGET_DIR.
    
    By default, files are sorted into folders based on their extensions:
    Images, Documents, Media, Code, Archives, and Others.
    
    Examples:
    
        \b
        # Organize current directory (preview only)
        file-organizer organize --dry-run
        
        \b
        # Organize Downloads folder
        file-organizer organize ~/Downloads
        
        \b
        # Organize by date instead of extension
        file-organizer organize ~/Photos --by-date
        
        \b
        # Copy files instead of moving
        file-organizer organize ~/Documents --copy
    """

    try:
        logger = setup_logging()
        organizer = FileOrganizer(target_dir, logger)
        organizer.organize(
            dry_run=dry_run,
            copy_mode=copy,
            by_date=by_date,
            recursive=recursive
            )
    except KeyboardInterrupt:
        console.print("\n[yellow]Operation cancelled by user.[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        logger = setup_logging()
        logger.exception("Unhandled exception in organize command")


@cli.command()
def undo():
    """
    Undo the last organize operation.
    
    This command reverts all file movements from the most recent
    organization, restoring files to their original locations.
    
    Example:
    
        \b
        file-organizer undo
    """

    try:
        FileOrganizer.undo()
    except KeyboardInterrupt:
        console.print("\n[yellow]Undo cancelled by user.[/yellow]")
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        logger = setup_logging()
        logger.exception("Unhandled exception in undo command")
     
if __name__ == '__main__':
    cli()