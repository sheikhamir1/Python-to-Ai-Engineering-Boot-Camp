"""
Core file organization logic including moving, sorting, and undo functionality.
"""

import json
import shutil
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
import logging

from rich.console import Console
from rich.table import Table
from rich.progress import track

from utils import (
    get_file_category,
    find_duplicates,
    is_hidden,
    get_unique_filename,
    get_date_category,
    setup_logging
)

console = Console()

class FileOrganizer:
    """
    Main Class For Organizing Files in A Directory.
    """

    def __init__(self, target_dir:Path , logger:Optional[logging.Logger] = None):
        """
        Initialize The FileOrganizer.

        Args:
            target_dir: Directory to Organize
            logger: Optional logger instance
        """
        self.target_dir = target_dir.resolve()
        self.logger = logger or setup_logging()
        self.history_file = Path.home() / '.file_organizer_history.json'
        self.operations: List[Dict[str, str]] = []

    def get_files(self, recursive:bool = False) ->List[Path]:
        """
        Get all files in the target directory.
        
        Args:
            recursive: If True, include files in subdirectories
            
        Returns:
            List of file paths
        """
        files = []

        if recursive:
            pattern = '**/*'
        else:
            pattern = '*'

        for item in self.target_dir.glob(pattern):
            #skip hidden files and directories
            if is_hidden(item):
                continue
            #Only include files, not directories 
            if item.is_file():
                files.append(item)

        self.logger.info(f"Found {len(files)} files in {self.target_dir}")
        return files

    def organize(
            self, dry_run:bool = False, 
            copy_mode:bool = False, 
            by_date:bool = False, 
            recursive:bool = False
        ) -> None:
        """
        Organize files in the target directory.
        
        Args:
            dry_run: If True, only preview changes without executing
            copy_mode: If True, copy files instead of moving them
            by_date: If True, organize by creation date instead of extension
            recursive: If True, include files in subdirectories
        """

        console.print(f"\n[bold cyan]Organizing: {self.target_dir}[/bold cyan]\n")
        self.logger.info(f"Starting organization - dry_run={dry_run}, copy={copy_mode}, by_date={by_date}")
        
        # Get all files
        files = self.get_files(recursive=recursive)

        if not files:
            console.print("[yellow]No files found to organize.[/yellow]")
            return
        
        # Find and handle duplicates
        duplicates = find_duplicates(files, self.logger)

        # Prepare operations
        operations = []
        
        # Process regular files
        for file_path in files:
            if by_date:
                category = get_date_category(file_path)
            else:
                category = get_file_category(file_path)

            dest_dir = self.target_dir / category
            dest_path = dest_dir / file_path.name

            # Skip if file is already in the correct location
            if file_path.parent == dest_dir:
                continue

            operations.append({
                "source" :str(file_path),
                "destination": str(dest_path),
                'category':category ,
                "type" : "organize"
            })

        # Process duplicates
        for file_hash, duplicate_files in duplicates.items():
            # Keep the first file, move the rest to Duplicates folder
            for dup_file in duplicate_files[1:]:
                dest_dir = self.target_dir / 'Duplicates'
                dest_path = get_unique_filename(dest_dir, dup_file.name)
                
                operations.append({
                    'source': str(dup_file),
                    'destination': str(dest_path),
                    'category': 'Duplicates',
                    'type': 'duplicate'
                })

        # Display preview
        self._display_operations(operations)
        
        if dry_run:
            console.print("\n[yellow]DRY RUN: No files were moved.[/yellow]")
            return
        
        # Execute operations
        self._execute_operations(operations, copy_mode)
        
        # Save history for undo
        if not copy_mode:
            self._save_history(operations)
        
        console.print("\n[bold green]✓ Organization complete![/bold green]")

    def _display_operations(self, operations: List[Dict[str, str]]) -> None:
            """
            Display a table of planned operations.
            
            Args:
                operations: List of operation dictionaries
            """
            if not operations:
                console.print("[yellow]No operations needed.[/yellow]")
                return
            
            table = Table(title="Planned Operations", show_lines=True)
            table.add_column("Source", style="cyan", no_wrap=False)
            table.add_column("→", style="bold white", justify="center")
            table.add_column("Destination", style="green", no_wrap=False)
            table.add_column("Category", style="magenta")
            table.add_column("Type", style="yellow")
            
            for op in operations[:50]:  # Show first 50 to avoid overwhelming output
                source = Path(op['source']).name
                dest = Path(op['destination']).name
                table.add_row(
                    source,
                    "→",
                    dest,
                    op['category'],
                    op['type']
                )
            
            if len(operations) > 50:
                table.add_row(
                    f"... and {len(operations) - 50} more operations",
                    "",
                    "",
                    "",
                    "",
                    style="dim"
                )
            
            console.print(table)
            console.print(f"\n[bold]Total operations: {len(operations)}[/bold]")

    def _execute_operations(
        self,
        operations: List[Dict[str, str]],
        copy_mode: bool
    ) -> None:
        """
        Execute the file operations.
        
        Args:
            operations: List of operation dictionaries
            copy_mode: If True, copy files instead of moving
        """
        action = "Copying" if copy_mode else "Moving"
        console.print(f"\n[bold]{action} files...[/bold]")
        
        success_count = 0
        error_count = 0
        
        for op in track(operations, description=f"{action}..."):
            source = Path(op['source'])
            destination = Path(op['destination'])
            
            try:
                # Create destination directory if it doesn't exist
                destination.parent.mkdir(parents=True, exist_ok=True)
                
                # Perform the operation
                if copy_mode:
                    shutil.copy2(source, destination)
                    self.logger.info(f"Copied: {source} -> {destination}")
                else:
                    shutil.move(str(source), str(destination))
                    self.logger.info(f"Moved: {source} -> {destination}")
                
                success_count += 1
                
            except PermissionError as e:
                error_msg = f"Permission denied: {source}"
                console.print(f"[red]⚠ {error_msg}[/red]")
                self.logger.error(f"{error_msg} - {e}")
                error_count += 1
                
            except Exception as e:
                error_msg = f"Error processing {source}: {e}"
                console.print(f"[red]⚠ {error_msg}[/red]")
                self.logger.error(error_msg)
                error_count += 1
        
        console.print(f"\n[green]✓ Success: {success_count}[/green]")
        if error_count > 0:
            console.print(f"[red]✗ Errors: {error_count}[/red]")

    def _save_history(self, operations: List[Dict[str, str]]) -> None:
            """
            Save operation history for undo functionality.
            
            Args:
                operations: List of operation dictionaries
            """
            history_data = {
                'timestamp': datetime.now().isoformat(),
                'target_dir': str(self.target_dir),
                'operations': operations
            }
            
            try:
                with open(self.history_file, 'w', encoding='utf-8') as f:
                    json.dump(history_data, f, indent=2)
                
                self.logger.info(f"Saved history to {self.history_file}")
            except Exception as e:
                console.print(f"[yellow]Warning: Could not save history: {e}[/yellow]")
                self.logger.error(f"Failed to save history: {e}")

    @staticmethod
    def undo() -> None:
        """
        Undo the last organization operation.
        """
        history_file = Path.home() / '.file_organizer_history.json'
        logger = setup_logging()
        
        if not history_file.exists():
            console.print("[yellow]No history found. Nothing to undo.[/yellow]")
            return
        
        try:
            with open(history_file, 'r', encoding='utf-8') as f:
                history_data = json.load(f)
            
            operations = history_data.get('operations', [])
            timestamp = history_data.get('timestamp', 'Unknown')
            
            if not operations:
                console.print("[yellow]No operations found in history.[/yellow]")
                return
            
            console.print(f"\n[bold cyan]Undoing operations from {timestamp}[/bold cyan]\n")
            
            # Reverse the operations
            success_count = 0
            error_count = 0
            
            for op in track(reversed(operations), description="Reverting...", total=len(operations)):
                source = Path(op['source'])
                destination = Path(op['destination'])
                
                try:
                    if destination.exists():
                        # Ensure source directory exists
                        source.parent.mkdir(parents=True, exist_ok=True)
                        
                        # Move file back
                        shutil.move(str(destination), str(source))
                        logger.info(f"Reverted: {destination} -> {source}")
                        success_count += 1
                    else:
                        logger.warning(f"File not found for undo: {destination}")
                        
                except PermissionError as e:
                    error_msg = f"Permission denied: {destination}"
                    console.print(f"[red]⚠ {error_msg}[/red]")
                    logger.error(f"{error_msg} - {e}")
                    error_count += 1
                    
                except Exception as e:
                    error_msg = f"Error reverting {destination}: {e}"
                    console.print(f"[red]⚠ {error_msg}[/red]")
                    logger.error(error_msg)
                    error_count += 1
            
            # Remove empty category directories
            target_dir = Path(history_data.get('target_dir', ''))
            if target_dir.exists():
                for category_dir in target_dir.iterdir():
                    if category_dir.is_dir() and not any(category_dir.iterdir()):
                        try:
                            category_dir.rmdir()
                            logger.info(f"Removed empty directory: {category_dir}")
                        except Exception as e:
                            logger.warning(f"Could not remove {category_dir}: {e}")
            
            # Clear history
            history_file.unlink()
            
            console.print(f"\n[green]✓ Undo complete: {success_count} files reverted[/green]")
            if error_count > 0:
                console.print(f"[red]✗ Errors: {error_count}[/red]")
            
        except json.JSONDecodeError:
            console.print("[red]Error: History file is corrupted.[/red]")
            logger.error("History file is corrupted")
        except Exception as e:
            console.print(f"[red]Error during undo: {e}[/red]")
            logger.error(f"Undo failed: {e}")
   

    