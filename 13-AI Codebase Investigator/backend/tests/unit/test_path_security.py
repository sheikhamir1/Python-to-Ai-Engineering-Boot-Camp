from app.core.path_security import normalize_and_validate_path
import os
def test_normalize_and_validate_path_accepts_valid_path():
    result = normalize_and_validate_path("/tmp/repos", "src/main.py")
    assert result.replace("\\", "/").endswith("tmp/repos/src/main.py")
def test_normalize_and_validate_path_blocks_traversal():
    try:
        normalize_and_validate_path("/tmp/repos", "../etc/passwd")
    except ValueError:
        assert True
        return
    assert False, "Expected ValueError for path traversal"