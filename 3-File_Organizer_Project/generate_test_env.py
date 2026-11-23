import os
import random
import time
import shutil
from pathlib import Path

def create_test_environment(base_dir="test_playground"):
    base_path = Path(base_dir)
    
    # Clean up existing test folder if it exists
    if base_path.exists():
        shutil.rmtree(base_path)
    base_path.mkdir()

    # 1. Create subdirectories to test the --recursive flag
    subdirs = ['folder_a', 'folder_b', 'folder_b/nested_c', 'folder_d_empty']
    for d in subdirs:
        (base_path / d).mkdir(parents=True)

    # File categories based exactly on your EXTENSION_MAPPINGS
    categories = {
        'Images': ['.jpg', '.png', '.svg', '.webp'],
        'Documents': ['.pdf', '.txt', '.docx', '.csv'],
        'Media': ['.mp4', '.mp3', '.mkv'],
        'Code': ['.py', '.js', '.json', '.cpp'],
        'Archives': ['.zip', '.tar', '.gz'],
        'Others': ['.xyz', '.unknown_ext', '.bak']
    }

    directories_with_files = [
        base_path, 
        base_path / 'folder_a', 
        base_path / 'folder_b', 
        base_path / 'folder_b' / 'nested_c'
    ]
    
    print(f"Generating test files in '{base_dir}'...")

    # 2. Generate standard files for category sorting
    file_counter = 1
    for cat, exts in categories.items():
        for ext in exts:
            # Place files randomly across the root and subdirectories
            for target_dir in random.sample(directories_with_files, 2):
                file_path = target_dir / f"{cat}_file_{file_counter}{ext}"
                with open(file_path, "wb") as f:
                    f.write(os.urandom(1024)) # 1KB random data
                file_counter += 1
    
    # 3. Generate EXACT duplicates (Same size, Same hash)
    # This tests the `find_duplicates` logic and `Duplicates` folder routing
    dup_content = b"This is a strictly duplicate file content used for testing hashes."
    with open(base_path / "original_duplicate.txt", "wb") as f: f.write(dup_content)
    with open(base_path / "folder_a" / "copy_1.txt", "wb") as f: f.write(dup_content)
    with open(base_path / "folder_b" / "nested_c" / "copy_2.txt", "wb") as f: f.write(dup_content)
    
    # 4. Generate SIZE COLLISION files (Same size, Different hash)
    # Tests the optimization in `find_duplicates` where it groups by size first, then hashes
    with open(base_path / "size_match_A.bin", "wb") as f: f.write(b"A" * 5000)
    with open(base_path / "folder_a" / "size_match_B.bin", "wb") as f: f.write(b"B" * 5000)

    # 5. Generate hidden files
    # Tests the `is_hidden` filter to ensure they are skipped
    with open(base_path / ".hidden_config.json", "w") as f: f.write('{"config": "secret"}')
    with open(base_path / "folder_b" / ".env", "w") as f: f.write("SECRET_KEY=123")

    # 6. Generate files with specific older timestamps to test --by-date
    # Tests the `get_date_category` (YYYY-MM) functionality
    date_files = [
        ("old_invoice.pdf", (2021, 5, 10)),   # Should go to 2021-05
        ("summer_vacation.jpg", (2022, 8, 15)), # Should go to 2022-08
        ("folder_a/old_script.py", (2020, 1, 5)) # Should go to 2020-01
    ]

    for filename, (year, month, day) in date_files:
        file_path = base_path / filename
        with open(file_path, "wb") as f: 
            f.write(b"Time travel data")
        
        # Create a timestamp tuple for os.utime
        timestamp = time.mktime((year, month, day, 12, 0, 0, 0, 0, -1))
        os.utime(file_path, (timestamp, timestamp))

    print(f"\nSuccess! Created test environment at: {base_path.absolute()}")
    print("You can now run your organizer tests against this directory.")

if __name__ == '__main__':
    create_test_environment()