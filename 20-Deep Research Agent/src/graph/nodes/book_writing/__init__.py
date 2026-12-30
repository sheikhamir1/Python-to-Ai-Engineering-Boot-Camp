"""
Book-Writing Architecture Nodes (NEW)

Phase 1-4: Atomic extraction, dedup, outline, evidence mapping, section writing, stitching.
"""
from src.graph.nodes.book_writing.toc_generator_node import toc_generator_node
from src.graph.nodes.book_writing.toc_approval_node import toc_approval_node
from src.graph.nodes.book_writing.section_writer_node import section_writer_node
from src.graph.nodes.book_writing.dedup_merge_node import dedup_merge_node
from src.graph.nodes.book_writing.generate_outline_node import generate_outline_node
from src.graph.nodes.book_writing.map_evidence_node import map_evidence_node
from src.graph.nodes.book_writing.write_section_node import write_section_node
from src.graph.nodes.book_writing.stitch_report_node import stitch_report_node

__all__ = [
    "toc_generator_node",
    "toc_approval_node",
    "section_writer_node",
    "dedup_merge_node",
    "generate_outline_node",
    "map_evidence_node",
    "write_section_node",
    "stitch_report_node",
]
