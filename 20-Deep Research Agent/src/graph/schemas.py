from pydantic import BaseModel, Field
from typing import List

# =============================================================================
# BOOK-WRITING ARCHITECTURE SCHEMAS
# =============================================================================

class TOCSection(BaseModel):
    """A single section in the Table of Contents."""
    title: str = Field(description="Section title")
    description: str = Field(description="Brief description of what this section covers")
    order: int = Field(description="Order number of this section")


class TOCOutput(BaseModel):
    """Structured output from the TOC generator node."""
    sections: List[TOCSection] = Field(
        description="List of table of contents sections in logical order"
    )
