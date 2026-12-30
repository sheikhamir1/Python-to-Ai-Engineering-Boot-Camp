"""
Stitch Report Node - Phase 4: Programmatic Report Assembly.

No LLM is used. Sections are read from individual .md files (written by write_section_node)
and concatenated into ONE final file with:
- Master Table of Contents at the beginning with clickable links
- All section content with footnote-style citations [^1]
- Sources/Bibliography section at the VERY END only with Pandoc footnote format [^1]: Title - URL
"""
import os
import re
from datetime import datetime
from typing import List, Dict, Tuple
from src.state.schemas import ResearchState
from src.utils.logger import (
    log,
    log_process_start,
    log_process_end,
    log_state_change,
)
from src.utils.checkpoint import save_checkpoint
from src.utils.logger import get_token_tracker
from langchain_core.messages import HumanMessage, SystemMessage
from src.graph.nodes.utils import _llm_with_fallback


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _collect_all_citations_and_sources(completed_sections: List[dict]) -> Dict[str, int]:
    """Collect all unique citation numbers from all sections and assign footnote numbers."""
    all_citation_nums = set()
    
    for section in completed_sections:
        file_path = section.get("file_path", "")
        if not file_path:
            continue
        content = _read_section_file(file_path)
        
        # Collect numeric citations like [123], [13, 14]
        for match in re.finditer(r'\[(\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
        
        # Evidence Block citations
        for match in re.finditer(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
    
    # Assign footnote numbers to citations (sorted)
    sorted_citations = sorted(all_citation_nums)
    return {str(c): i for i, c in enumerate(sorted(sorted_citations), 1)}


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _process_section_content(content: str, title: str) -> str:
    """Process a single section's content: clean up."""
    # Remove duplicate heading (handle leading blank lines too)
    lines = content.split('\n')
    # Skip leading blank lines
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip() != '':
            start_idx = i
            break
    # Check if first non-blank line is the heading
    if start_idx < len(lines) and lines[start_idx].strip() == f"## {title}":
        lines = lines[start_idx+1:]
    content = '\n'.join(lines)
    
    # Remove any remaining "### Sources" or "**Sources:**" lines and bullet sources
    lines = content.split('\n')
    filtered = []
    skip = False
    for line in lines:
        if line.strip().startswith(('### Sources', '**Sources:**')):
            skip = True
            continue
        if skip and line.strip().startswith('- '):
            continue
        if skip and line.strip() == '':
            skip = False
            continue
        if not skip:
            filtered.append(line)
    content = '\n'.join(filtered).strip()
    
    # Remove duplicate consecutive headings
    lines = content.split('\n')
    filtered = []
    prev_h = False
    for line in lines:
        is_h = line.strip().startswith('## ')
        if is_h and filtered and filtered[-1].strip().startswith('## '):
            continue
        filtered.append(line)
        prev_h = line.strip().startswith('## ')
    content = '\n'.join(filtered).strip()
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _replace_citations(text: str, citation_to_footnote: dict) -> str:
    """Replace all citation patterns with footnote markers [^N]."""
    content = text
    
    # Replace regular citations [246], [13, 14] -> [^N]
    def repl_cite(m):
        refs = [r for r in re.split(r'[\s,:]+', m.group(1).strip()) if r.isdigit()]
        markers = [f"[^{citation_to_footnote.get(r, '?')}]" for r in refs if r in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[(\d+(?:[\s,:]+\d+)*)\]', repl_cite, content)
    
    # Replace Evidence Block citations [Evidence Block 25] -> [^N]
    def repl_evidence(m):
        nums = [n for n in re.split(r'[\s,:]+', m.group(1).strip()) if n.isdigit()]
        markers = [f"[^{citation_to_footnote.get(n, '?')}]" for n in nums if n in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', repl_evidence, content)
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _collect_all_sources(completed_sections: List[dict]) -> List[Tuple[str, str]]:
    """Collect all unique sources from section metadata, return list of (title, url) preserving order."""
    seen_urls = set()
    all_sources = []
    
    for section in completed_sections:
        for src in section.get("sources", []):
            # Parse "Title - URL" format
            if " - http" in src:
                parts = src.rsplit(" - http", 1)
                if len(parts) == 2:
                    title = parts[0].strip()
                    url = "http" + parts[1].strip()
                else:
                    title = src
                    url = ""
            else:
                title = src
                url = ""
            
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_sources.append((title.strip(), url))
    
    return all_sources


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _collect_all_citations(completed_sections: List[dict]) -> Dict[str, int]:
    """Collect all unique citation numbers from all sections and assign footnote numbers."""
    all_citation_nums = set()
    
    for section in completed_sections:
        file_path = section.get("file_path", "")
        if not file_path:
            continue
        content = _read_section_file(file_path)
        
        # Collect numeric citations like [123], [13, 14]
        for match in re.finditer(r'\[(\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
        
        # Evidence Block citations
        for match in re.finditer(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
    
    sorted_citations = sorted(all_citation_nums)
    return {str(c): i for i, c in enumerate(sorted(sorted_citations), 1)}


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _process_section_content(content: str, title: str) -> str:
    """Process a single section's content: clean up."""
    # Remove duplicate heading (handle leading blank lines too)
    lines = content.split('\n')
    # Skip leading blank lines
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip() != '':
            start_idx = i
            break
    # Check if first non-blank line is the heading
    if start_idx < len(lines) and lines[start_idx].strip() == f"## {title}":
        lines = lines[start_idx+1:]
    content = '\n'.join(lines)
    
    # Remove any remaining "### Sources" or "**Sources:**" lines and bullet sources
    lines = content.split('\n')
    filtered = []
    skip = False
    for line in lines:
        if line.strip().startswith(('### Sources', '**Sources:**')):
            skip = True
            continue
        if skip and line.strip().startswith('- '):
            continue
        if skip and line.strip() == '':
            skip = False
            continue
        if not skip:
            filtered.append(line)
    content = '\n'.join(filtered).strip()
    
    # Remove duplicate consecutive headings
    lines = content.split('\n')
    filtered = []
    prev_h = False
    for line in lines:
        is_h = line.strip().startswith('## ')
        if is_h and filtered and filtered[-1].strip().startswith('## '):
            continue
        filtered.append(line)
        prev_h = line.strip().startswith('## ')
    content = '\n'.join(filtered).strip()
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _replace_citations(text: str, citation_to_footnote: dict) -> str:
    """Replace all citation patterns with footnote markers [^N]."""
    content = text
    
    # Replace regular citations [246], [13, 14] -> [^N]
    def repl_cite(m):
        refs = [r for r in re.split(r'[\s,:]+', m.group(1).strip()) if r.isdigit()]
        markers = [f"[^{citation_to_footnote.get(r, '?')}]" for r in refs if r in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[(\d+(?:[\s,:]+\d+)*)\]', repl_cite, content)
    
    # Replace Evidence Block citations [Evidence Block 25] -> [^N]
    def repl_evidence(m):
        nums = [n for n in re.split(r'[\s,:]+', m.group(1).strip()) if n.isdigit()]
        markers = [f"[^{citation_to_footnote.get(n, '?')}]" for n in nums if n in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', repl_evidence, content)
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _collect_all_sources(completed_sections: List[dict]) -> List[Tuple[str, str]]:
    """Collect all unique sources from section metadata, return list of (title, url) preserving order."""
    seen_urls = set()
    all_sources = []
    
    for section in completed_sections:
        for src in section.get("sources", []):
            # Parse "Title - URL" format
            if " - http" in src:
                parts = src.rsplit(" - http", 1)
                if len(parts) == 2:
                    title = parts[0].strip()
                    url = "http" + parts[1].strip()
                else:
                    title = src
                    url = ""
            else:
                title = src
                url = ""
            
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_sources.append((title.strip(), url))
    
    return all_sources


def _collect_all_citations(completed_sections: List[dict]) -> Dict[str, int]:
    """Collect all unique citation numbers from all sections and assign footnote numbers."""
    all_citation_nums = set()
    
    for section in completed_sections:
        file_path = section.get("file_path", "")
        if not file_path:
            continue
        content = _read_section_file(file_path)
        
        # Collect numeric citations like [123], [13, 14]
        for match in re.finditer(r'\[(\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
        
        # Evidence Block citations
        for match in re.finditer(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
    
    sorted_citations = sorted(all_citation_nums)
    return {str(c): i for i, c in enumerate(sorted(sorted_citations), 1)}


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _process_section_content(content: str, title: str) -> str:
    """Process a single section's content: clean up."""
    # Remove duplicate heading (handle leading blank lines too)
    lines = content.split('\n')
    # Skip leading blank lines
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip() != '':
            start_idx = i
            break
    # Check if first non-blank line is the heading
    if start_idx < len(lines) and lines[start_idx].strip() == f"## {title}":
        lines = lines[start_idx+1:]
    content = '\n'.join(lines)
    
    # Remove any remaining "### Sources" or "**Sources:**" lines and bullet sources
    lines = content.split('\n')
    filtered = []
    skip = False
    for line in lines:
        if line.strip().startswith(('### Sources', '**Sources:**')):
            skip = True
            continue
        if skip and line.strip().startswith('- '):
            continue
        if skip and line.strip() == '':
            skip = False
            continue
        if not skip:
            filtered.append(line)
    content = '\n'.join(filtered).strip()
    
    # Remove duplicate consecutive headings
    lines = content.split('\n')
    filtered = []
    prev_h = False
    for line in lines:
        is_h = line.strip().startswith('## ')
        if is_h and filtered and filtered[-1].strip().startswith('## '):
            continue
        filtered.append(line)
        prev_h = line.strip().startswith('## ')
    content = '\n'.join(filtered).strip()
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _replace_citations(text: str, citation_to_footnote: dict) -> str:
    """Replace all citation patterns with footnote markers [^N]."""
    content = text
    
    # Replace regular citations [246], [13, 14] -> [^N]
    def repl_cite(m):
        refs = [r for r in re.split(r'[\s,:]+', m.group(1).strip()) if r.isdigit()]
        markers = [f"[^{citation_to_footnote.get(r, '?')}]" for r in refs if r in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[(\d+(?:[\s,:]+\d+)*)\]', repl_cite, content)
    
    # Replace Evidence Block citations [Evidence Block 25] -> [^N]
    def repl_evidence(m):
        nums = [n for n in re.split(r'[\s,:]+', m.group(1).strip()) if n.isdigit()]
        markers = [f"[^{citation_to_footnote.get(n, '?')}]" for n in nums if n in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', repl_evidence, content)
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _collect_all_sources(completed_sections: List[dict]) -> List[Tuple[str, str]]:
    """Collect all unique sources from section metadata, return list of (title, url) preserving order."""
    seen_urls = set()
    all_sources = []
    
    for section in completed_sections:
        for src in section.get("sources", []):
            # Parse "Title - URL" format
            if " - http" in src:
                parts = src.rsplit(" - http", 1)
                if len(parts) == 2:
                    title = parts[0].strip()
                    url = "http" + parts[1].strip()
                else:
                    title = src
                    url = ""
            else:
                title = src
                url = ""
            
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_sources.append((title.strip(), url))
    
    return all_sources


def _collect_all_citations(completed_sections: List[dict]) -> Dict[str, int]:
    """Collect all unique citation numbers from all sections and assign footnote numbers."""
    all_citation_nums = set()
    
    for section in completed_sections:
        file_path = section.get("file_path", "")
        if not file_path:
            continue
        content = _read_section_file(file_path)
        
        # Collect numeric citations like [123], [13, 14]
        for match in re.finditer(r'\[(\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
        
        # Evidence Block citations
        for match in re.finditer(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
    
    sorted_citations = sorted(all_citation_nums)
    return {str(c): i for i, c in enumerate(sorted(sorted_citations), 1)}


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _process_section_content(content: str, title: str) -> str:
    """Process a single section's content: clean up."""
    # Remove duplicate heading (handle leading blank lines too)
    lines = content.split('\n')
    # Skip leading blank lines
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip() != '':
            start_idx = i
            break
    # Check if first non-blank line is the heading
    if start_idx < len(lines) and lines[start_idx].strip() == f"## {title}":
        lines = lines[start_idx+1:]
    content = '\n'.join(lines)
    
    # Remove any remaining "### Sources" or "**Sources:**" lines and bullet sources
    lines = content.split('\n')
    filtered = []
    skip = False
    for line in lines:
        if line.strip().startswith(('### Sources', '**Sources:**')):
            skip = True
            continue
        if skip and line.strip().startswith('- '):
            continue
        if skip and line.strip() == '':
            skip = False
            continue
        if not skip:
            filtered.append(line)
    content = '\n'.join(filtered).strip()
    
    # Remove duplicate consecutive headings
    lines = content.split('\n')
    filtered = []
    prev_h = False
    for line in lines:
        is_h = line.strip().startswith('## ')
        if is_h and filtered and filtered[-1].strip().startswith('## '):
            continue
        filtered.append(line)
        prev_h = line.strip().startswith('## ')
    content = '\n'.join(filtered).strip()
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _replace_citations(text: str, citation_to_footnote: dict) -> str:
    """Replace all citation patterns with footnote markers [^N]."""
    content = text
    
    # Replace regular citations [246], [13, 14] -> [^N]
    def repl_cite(m):
        refs = [r for r in re.split(r'[\s,:]+', m.group(1).strip()) if r.isdigit()]
        markers = [f"[^{citation_to_footnote.get(r, '?')}]" for r in refs if r in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[(\d+(?:[\s,:]+\d+)*)\]', repl_cite, content)
    
    # Replace Evidence Block citations [Evidence Block 25] -> [^N]
    def repl_evidence(m):
        nums = [n for n in re.split(r'[\s,:]+', m.group(1).strip()) if n.isdigit()]
        markers = [f"[^{citation_to_footnote.get(n, '?')}]" for n in nums if n in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', repl_evidence, content)
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _collect_all_sources(completed_sections: List[dict]) -> List[Tuple[str, str]]:
    """Collect all unique sources from section metadata, return list of (title, url) preserving order."""
    seen_urls = set()
    all_sources = []
    
    for section in completed_sections:
        for src in section.get("sources", []):
            # Parse "Title - URL" format
            if " - http" in src:
                parts = src.rsplit(" - http", 1)
                if len(parts) == 2:
                    title = parts[0].strip()
                    url = "http" + parts[1].strip()
                else:
                    title = src
                    url = ""
            else:
                title = src
                url = ""
            
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_sources.append((title.strip(), url))
    
    return all_sources


def _collect_all_citations(completed_sections: List[dict]) -> Dict[str, int]:
    """Collect all unique citation numbers from all sections and assign footnote numbers."""
    all_citation_nums = set()
    
    for section in completed_sections:
        file_path = section.get("file_path", "")
        if not file_path:
            continue
        content = _read_section_file(file_path)
        
        # Collect numeric citations like [123], [13, 14]
        for match in re.finditer(r'\[(\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
        
        # Evidence Block citations
        for match in re.finditer(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
    
    sorted_citations = sorted(all_citation_nums)
    return {str(c): i for i, c in enumerate(sorted(sorted_citations), 1)}


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _process_section_content(content: str, title: str) -> str:
    """Process a single section's content: clean up."""
    # Remove duplicate heading (handle leading blank lines too)
    lines = content.split('\n')
    # Skip leading blank lines
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip() != '':
            start_idx = i
            break
    # Check if first non-blank line is the heading
    if start_idx < len(lines) and lines[start_idx].strip() == f"## {title}":
        lines = lines[start_idx+1:]
    content = '\n'.join(lines)
    
    # Remove any remaining "### Sources" or "**Sources:**" lines and bullet sources
    lines = content.split('\n')
    filtered = []
    skip = False
    for line in lines:
        if line.strip().startswith(('### Sources', '**Sources:**')):
            skip = True
            continue
        if skip and line.strip().startswith('- '):
            continue
        if skip and line.strip() == '':
            skip = False
            continue
        if not skip:
            filtered.append(line)
    content = '\n'.join(filtered).strip()
    
    # Remove duplicate consecutive headings
    lines = content.split('\n')
    filtered = []
    prev_h = False
    for line in lines:
        is_h = line.strip().startswith('## ')
        if is_h and filtered and filtered[-1].strip().startswith('## '):
            continue
        filtered.append(line)
        prev_h = line.strip().startswith('## ')
    content = '\n'.join(filtered).strip()
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _replace_citations(text: str, citation_to_footnote: dict) -> str:
    """Replace all citation patterns with footnote markers [^N]."""
    content = text
    
    # Replace regular citations [246], [13, 14] -> [^N]
    def repl_cite(m):
        refs = [r for r in re.split(r'[\s,:]+', m.group(1).strip()) if r.isdigit()]
        markers = [f"[^{citation_to_footnote.get(r, '?')}]" for r in refs if r in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[(\d+(?:[\s,:]+\d+)*)\]', repl_cite, content)
    
    # Replace Evidence Block citations [Evidence Block 25] -> [^N]
    def repl_evidence(m):
        nums = [n for n in re.split(r'[\s,:]+', m.group(1).strip()) if n.isdigit()]
        markers = [f"[^{citation_to_footnote.get(n, '?')}]" for n in nums if n in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', repl_evidence, content)
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _collect_all_sources(completed_sections: List[dict]) -> List[Tuple[str, str]]:
    """Collect all unique sources from section metadata, return list of (title, url) preserving order."""
    seen_urls = set()
    all_sources = []
    
    for section in completed_sections:
        for src in section.get("sources", []):
            # Parse "Title - URL" format
            if " - http" in src:
                parts = src.rsplit(" - http", 1)
                if len(parts) == 2:
                    title = parts[0].strip()
                    url = "http" + parts[1].strip()
                else:
                    title = src
                    url = ""
            else:
                title = src
                url = ""
            
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_sources.append((title.strip(), url))
    
    return all_sources


def _collect_all_citations(completed_sections: List[dict]) -> Dict[str, int]:
    """Collect all unique citation numbers from all sections and assign footnote numbers."""
    all_citation_nums = set()
    
    for section in completed_sections:
        file_path = section.get("file_path", "")
        if not file_path:
            continue
        content = _read_section_file(file_path)
        
        # Collect numeric citations like [123], [13, 14]
        for match in re.finditer(r'\[(\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
        
        # Evidence Block citations
        for match in re.finditer(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
    
    sorted_citations = sorted(all_citation_nums)
    return {str(c): i for i, c in enumerate(sorted(sorted_citations), 1)}


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _process_section_content(content: str, title: str) -> str:
    """Process a single section's content: clean up."""
    # Remove duplicate heading (handle leading blank lines too)
    lines = content.split('\n')
    # Skip leading blank lines
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip() != '':
            start_idx = i
            break
    # Check if first non-blank line is the heading
    if start_idx < len(lines) and lines[start_idx].strip() == f"## {title}":
        lines = lines[start_idx+1:]
    content = '\n'.join(lines)
    
    # Remove any remaining "### Sources" or "**Sources:**" lines and bullet sources
    lines = content.split('\n')
    filtered = []
    skip = False
    for line in lines:
        if line.strip().startswith(('### Sources', '**Sources:**')):
            skip = True
            continue
        if skip and line.strip().startswith('- '):
            continue
        if skip and line.strip() == '':
            skip = False
            continue
        if not skip:
            filtered.append(line)
    content = '\n'.join(filtered).strip()
    
    # Remove duplicate consecutive headings
    lines = content.split('\n')
    filtered = []
    prev_h = False
    for line in lines:
        is_h = line.strip().startswith('## ')
        if is_h and filtered and filtered[-1].strip().startswith('## '):
            continue
        filtered.append(line)
        prev_h = line.strip().startswith('## ')
    content = '\n'.join(filtered).strip()
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _replace_citations(text: str, citation_to_footnote: dict) -> str:
    """Replace all citation patterns with footnote markers [^N]."""
    content = text
    
    # Replace regular citations [246], [13, 14] -> [^N]
    def repl_cite(m):
        refs = [r for r in re.split(r'[\s,:]+', m.group(1).strip()) if r.isdigit()]
        markers = [f"[^{citation_to_footnote.get(r, '?')}]" for r in refs if r in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[(\d+(?:[\s,:]+\d+)*)\]', repl_cite, content)
    
    # Replace Evidence Block citations [Evidence Block 25] -> [^N]
    def repl_evidence(m):
        nums = [n for n in re.split(r'[\s,:]+', m.group(1).strip()) if n.isdigit()]
        markers = [f"[^{citation_to_footnote.get(n, '?')}]" for n in nums if n in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', repl_evidence, content)
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _collect_all_sources(completed_sections: List[dict]) -> List[Tuple[str, str]]:
    """Collect all unique sources from section metadata, return list of (title, url) preserving order."""
    seen_urls = set()
    all_sources = []
    
    for section in completed_sections:
        for src in section.get("sources", []):
            # Parse "Title - URL" format
            if " - http" in src:
                parts = src.rsplit(" - http", 1)
                if len(parts) == 2:
                    title = parts[0].strip()
                    url = "http" + parts[1].strip()
                else:
                    title = src
                    url = ""
            else:
                title = src
                url = ""
            
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_sources.append((title.strip(), url))
    
    return all_sources


def _collect_all_citations(completed_sections: List[dict]) -> Dict[str, int]:
    """Collect all unique citation numbers from all sections and assign footnote numbers."""
    all_citation_nums = set()
    
    for section in completed_sections:
        file_path = section.get("file_path", "")
        if not file_path:
            continue
        content = _read_section_file(file_path)
        
        # Collect numeric citations like [123], [13, 14]
        for match in re.finditer(r'\[(\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
        
        # Evidence Block citations
        for match in re.finditer(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
    
    sorted_citations = sorted(all_citation_nums)
    return {str(c): i for i, c in enumerate(sorted(sorted_citations), 1)}


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _process_section_content(content: str, title: str) -> str:
    """Process a single section's content: clean up."""
    # Remove duplicate heading (handle leading blank lines too)
    lines = content.split('\n')
    # Skip leading blank lines
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip() != '':
            start_idx = i
            break
    # Check if first non-blank line is the heading
    if start_idx < len(lines) and lines[start_idx].strip() == f"## {title}":
        lines = lines[start_idx+1:]
    content = '\n'.join(lines)
    
    # Remove any remaining "### Sources" or "**Sources:**" lines and bullet sources
    lines = content.split('\n')
    filtered = []
    skip = False
    for line in lines:
        if line.strip().startswith(('### Sources', '**Sources:**')):
            skip = True
            continue
        if skip and line.strip().startswith('- '):
            continue
        if skip and line.strip() == '':
            skip = False
            continue
        if not skip:
            filtered.append(line)
    content = '\n'.join(filtered).strip()
    
    # Remove duplicate consecutive headings
    lines = content.split('\n')
    filtered = []
    prev_h = False
    for line in lines:
        is_h = line.strip().startswith('## ')
        if is_h and filtered and filtered[-1].strip().startswith('## '):
            continue
        filtered.append(line)
        prev_h = line.strip().startswith('## ')
    content = '\n'.join(filtered).strip()
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _replace_citations(text: str, citation_to_footnote: dict) -> str:
    """Replace all citation patterns with footnote markers [^N]."""
    content = text
    
    # Replace regular citations [246], [13, 14] -> [^N]
    def repl_cite(m):
        refs = [r for r in re.split(r'[\s,:]+', m.group(1).strip()) if r.isdigit()]
        markers = [f"[^{citation_to_footnote.get(r, '?')}]" for r in refs if r in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[(\d+(?:[\s,:]+\d+)*)\]', repl_cite, content)
    
    # Replace Evidence Block citations [Evidence Block 25] -> [^N]
    def repl_evidence(m):
        nums = [n for n in re.split(r'[\s,:]+', m.group(1).strip()) if n.isdigit()]
        markers = [f"[^{citation_to_footnote.get(n, '?')}]" for n in nums if n in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', repl_evidence, content)
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _collect_all_sources(completed_sections: List[dict]) -> List[Tuple[str, str]]:
    """Collect all unique sources from section metadata, return list of (title, url) preserving order."""
    seen_urls = set()
    all_sources = []
    
    for section in completed_sections:
        for src in section.get("sources", []):
            # Parse "Title - URL" format
            if " - http" in src:
                parts = src.rsplit(" - http", 1)
                if len(parts) == 2:
                    title = parts[0].strip()
                    url = "http" + parts[1].strip()
                else:
                    title = src
                    url = ""
            else:
                title = src
                url = ""
            
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_sources.append((title.strip(), url))
    
    return all_sources


def _collect_all_citations(completed_sections: List[dict]) -> Dict[str, int]:
    """Collect all unique citation numbers from all sections and assign footnote numbers."""
    all_citation_nums = set()
    
    for section in completed_sections:
        file_path = section.get("file_path", "")
        if not file_path:
            continue
        content = _read_section_file(file_path)
        
        # Collect numeric citations like [123], [13, 14]
        for match in re.finditer(r'\[(\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
        
        # Evidence Block citations
        for match in re.finditer(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', content):
            for n in re.split(r'[\s,:]+', match.group(1).strip()):
                if n.strip().isdigit():
                    all_citation_nums.add(int(n.strip()))
    
    sorted_citations = sorted(all_citation_nums)
    return {str(c): i for i, c in enumerate(sorted(sorted_citations), 1)}


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def _process_section_content(content: str, title: str) -> str:
    """Process a single section's content: clean up."""
    # Remove duplicate heading (handle leading blank lines too)
    lines = content.split('\n')
    # Skip leading blank lines
    start_idx = 0
    for i, line in enumerate(lines):
        if line.strip() != '':
            start_idx = i
            break
    # Check if first non-blank line is the heading
    if start_idx < len(lines) and lines[start_idx].strip() == f"## {title}":
        lines = lines[start_idx+1:]
    content = '\n'.join(lines)
    
    # Remove any remaining "### Sources" or "**Sources:**" lines and bullet sources
    lines = content.split('\n')
    filtered = []
    skip = False
    for line in lines:
        if line.strip().startswith(('### Sources', '**Sources:**')):
            skip = True
            continue
        if skip and line.strip().startswith('- '):
            continue
        if skip and line.strip() == '':
            skip = False
            continue
        if not skip:
            filtered.append(line)
    content = '\n'.join(filtered).strip()
    
    # Remove duplicate consecutive headings
    lines = content.split('\n')
    filtered = []
    prev_h = False
    for line in lines:
        is_h = line.strip().startswith('## ')
        if is_h and filtered and filtered[-1].strip().startswith('## '):
            continue
        filtered.append(line)
        prev_h = line.strip().startswith('## ')
    content = '\n'.join(filtered).strip()
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _replace_citations(text: str, citation_to_footnote: dict) -> str:
    """Replace all citation patterns with footnote markers [^N]."""
    content = text
    
    # Replace regular citations [246], [13, 14] -> [^N]
    def repl_cite(m):
        refs = [r for r in re.split(r'[\s,:]+', m.group(1).strip()) if r.isdigit()]
        markers = [f"[^{citation_to_footnote.get(r, '?')}]" for r in refs if r in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[(\d+(?:[\s,:]+\d+)*)\]', repl_cite, content)
    
    # Replace Evidence Block citations [Evidence Block 25] -> [^N]
    def repl_evidence(m):
        nums = [n for n in re.split(r'[\s,:]+', m.group(1).strip()) if n.isdigit()]
        markers = [f"[^{citation_to_footnote.get(n, '?')}]" for n in nums if n in citation_to_footnote]
        return " ".join(markers) or "[^?]"
    
    content = re.sub(r'\[Evidence Block (\d+(?:[\s,:]+\d+)*)\]', repl_evidence, content)
    
    # Remove inline URLs in parentheses
    content = re.sub(r'\(https?://[^)]+\)', '', content)
    
    return content


def _read_section_file(file_path: str) -> str:
    """Read section content from file."""
    if not file_path or not os.path.exists(file_path):
        return ""
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()



def _generate_short_title(topic: str) -> str:
    """Generate a short, safe filename from the topic using the LLM."""
    messages = [
        SystemMessage(content="You are a title generator. Given a research topic, generate a SHORT title (max 50 characters) that captures the essence of the topic. Output ONLY the title, nothing else. Use only alphanumeric characters and hyphens. No special characters, no punctuation, no quotes."),
        HumanMessage(content=f"Generate a short title for this research topic (max 50 chars, alphanumeric and hyphens only): {topic}"),
    ]
    
    result = _llm_with_fallback(
        messages,
        model_tier="gemini",
        node_name="stitch_report_node",
        temperature=0.3,
        max_tokens=100,
    )
    
    if result is None:
        # Fallback: truncate and sanitize
        safe = "".join(c if c.isalnum() or c in (" ", "-", "_") else "_" for c in topic)
        return safe.strip().replace(" ", "_")[:60]
    
    if hasattr(result, "content"):
        title = str(result.content).strip()
    else:
        title = str(result).strip()
    
    # Sanitize: keep only alphanumeric, spaces, hyphens
    title = re.sub(r'[^a-zA-Z0-9\s-]', '', title)
    title = title.strip().replace(" ", "_")
    
    # Truncate to 60 chars
    if len(title) > 60:
        title = title[:60]
    
    # If empty, fallback
    if not title:
        safe = "".join(c if c.isalnum() or c in (" ", "-", "_") else "_" for c in topic)
        title = safe.strip().replace(" ", "_")[:60]
    
    return title


def stitch_report_node(state: ResearchState) -> dict:
    """Phase 4: Programmatically stitch all completed sections into ONE final report file.

    No LLM is used. All content comes from individual .md files written by write_section_node.
    Produces a single .md file with:
    - Clickable Table of Contents
    - Clean section content with footnote citations [^N]
    - Sources & Bibliography section at the VERY END with Pandoc footnote format [^N]: Title - URL
    """
    log_process_start(
        "stitch_report_node", f"sections={len(state.get('completed_sections', []))}"
    )

    # --- CHECKPOINT: Skip if already completed ---
    run_id = state.get("run_id", "unknown")
    if state.get("final_report"):
        log(f"Stitch Report: SKIPPED (already completed, {len(state['final_report'])} chars)", "STEP")
        return state

    topic = state["topic"]
    completed_sections = state.get("completed_sections", [])
    master_outline = state.get("master_outline", [])

    log(f"Stitch Report: assembling {len(completed_sections)} sections into ONE file", "STEP")

    # Collect all citation numbers and sources from all sections
    citation_to_footnote = _collect_all_citations(completed_sections)
    all_sources = _collect_all_sources(completed_sections)
    log(f"Stitch Report: {len(citation_to_footnote)} citation footnotes, {len(all_sources)} unique sources", "STEP")

    lines: List[str] = []

    # Title - heading + topic in small italic
    lines.append("# Research Report")
    lines.append("")
    lines.append(f"*<small>{topic}</small>*")

    # Report Summary (shown in report so user can see anytime)
    total_words = sum(s.get("word_count", 0) for s in completed_sections)
    all_sources = _collect_all_sources(completed_sections)
    tracker = get_token_tracker()
    lines.append("## Report Summary")
    lines.append("")
    lines.append(f"- **Topic:** {topic}")
    lines.append(f"- **Sections:** {len(completed_sections)}")
    lines.append(f"- **Total Words:** {total_words:,}")
    lines.append(f"- **Unique Sources:** {len(all_sources)}")
    lines.append(f"- **Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("")

    # Token usage by node
    if tracker:
        lines.append("### Token Usage by Node")
        lines.append("")
        for node_name, stats in tracker.items():
            lines.append(f"- **{node_name}**: calls={stats['calls']}, input={stats['input']:,}, output={stats['output']:,}, total={stats['total']:,}")
        grand_total = sum(s["total"] for s in tracker.values())
        lines.append(f"- **TOTAL LLM TOKENS:** {grand_total:,}")
        lines.append("")

    lines.append("---")
    lines.append("")

    # Master Table of Contents (clickable links)
    lines.append("## Table of Contents")
    lines.append("")
    leaf_nodes = [n for n in master_outline if n.get("is_leaf")]
    leaf_nodes.sort(key=lambda n: n.get("order", 0))
    for i, leaf in enumerate(leaf_nodes):
        title = leaf.get('title', 'Untitled Section')
        anchor = title.lower().replace(' ', '-').replace(',', '').replace('&', 'and').replace('—', '').replace(':', '').replace('.', '')
        lines.append(f"{i+1}. [{title}](#{i+1}-{anchor})")
    lines.append("")
    lines.append("---")
    lines.append("")

    # All sections in order (read from files)
    for i, section in enumerate(completed_sections):
        section_title = section.get("title", "Untitled Section")
        file_path = section.get("file_path", "")
        section_content = _read_section_file(file_path)

        # Clean and process section content
        processed_content = _process_section_content(section_content, section_title)
        processed_content = _replace_citations(processed_content, citation_to_footnote)

        # Section heading with anchor for TOC linking
        anchor = section_title.lower().replace(' ', '-').replace(',', '').replace('&', 'and').replace('—', '').replace(':', '').replace('.', '')
        lines.append(f"<a id=\"{i+1}-{anchor}\"></a>")
        lines.append(f"## {i+1}. {section_title}")
        lines.append("")
        lines.append(processed_content)
        lines.append("")

        # Section separator (except last)
        if i < len(completed_sections) - 1:
            lines.append("---")
            lines.append("")

    # Master Bibliography / Sources section (ONLY at the very end) - Pandoc footnote format
    lines.append("---")
    lines.append("")
    lines.append("## Sources & Bibliography")
    lines.append("")

    for i, (title, url) in enumerate(all_sources, 1):
        lines.append(f"[^{i}]: {title} - {url}")

    lines.append("")

    # Clean up multiple consecutive separator lines (collapse --- --- into single ---)
    content = "\n".join(lines)
    content = re.sub(r'\n---\n---\n', '\n---\n', content)
    content = re.sub(r'\n---\n---\n', '\n---\n', content)
    content = re.sub(r'\n---\n---\n', '\n---\n', content)

    log(f"Stitch Report: final report generated, length={len(content)} chars", "RESULT")
    log_state_change(
        "final_report",
        None,
        content[:1000] + "..." if len(content) > 1000 else content,
    )
    log_state_change("research_phase", state.get("research_phase"), "done")

    # --- Save ONE report file ---
    output_dir = os.path.join(
        os.path.dirname(
            os.path.dirname(
                os.path.dirname(
                    os.path.dirname(
                        os.path.dirname(os.path.abspath(__file__))
                    )
                )
            )
        ),
        "output",
    )
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    # Generate short title using LLM to avoid Windows path length limits
    short_title = _generate_short_title(topic)
    output_filename = f"{short_title}_{timestamp}.md"
    output_path = os.path.join(output_dir, output_filename)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)

    log(f"Stitch Report: report saved to {output_path}", "RESULT")
    print(f"\n{'='*60}")
    print(f"REPORT SAVED: {output_path}")
    print(f"{'='*60}\n")

    new_state = {
        **state,
        "final_report": content,
        "research_phase": "done",
    }

    log_process_end(
        "stitch_report_node", f"final_report_length={len(content)} chars"
    )

    # --- CHECKPOINT: Save state after completion ---
    save_checkpoint(run_id, "stitch_report", new_state)

    return new_state