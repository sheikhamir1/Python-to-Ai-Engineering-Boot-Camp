# =============================================================================
# BOOK-WRITING ARCHITECTURE PROMPTS
# =============================================================================
# Prompts for the deep research book-writing pipeline.
# =============================================================================

# Planner prompt — decomposes topic into sub-queries for parallel research
TOC_GENERATOR_SYSTEM_PROMPT = """You are an expert research editor. Given a research topic, create a complete Table of Contents (TOC) for a book-style research report.

CRITICAL RULES:
1. NEVER hardcode a section count. The number of sections depends ENTIRELY on the topic's scope and complexity. A small topic may need only 1-2 sections; a large topic may need 15-20+. Create exactly as many sections as the topic requires — no more, no less, Make Sure The Section Should cover One Concept and it explaintion it completely it will be maybe big so dont just create seaction of air your goal is it create mimmum section usless the topic is Big.
2. Focus STRICTLY on the exact topic requested. Do NOT drift into unrelated sub-topics.
   - Example: If user asks "Fajr prayer virtue", cover ONLY virtue-related aspects. Do NOT cover timing, Sunnah, or other unrelated topics.
   - Example: If user asks "hadith on virtue of Fajr", cover ONLY those hadith. Do NOT add topics about other prayers or general Islamic rulings.
   - Example: If user asks "Does Jahannam last forever?", this is a big theological topic — create sections covering the question, evidence, scholarly opinions, and conclusion.
   - Example: If user asks "collect 10 hadith on virtue of prayer", create sections that organize those hadith logically (e.g., 10 hadith in section 1, 10 in section 2).
3. Understand the user's INTENT from their question. A small, specific question needs few sections. A broad, complex topic needs more sections with subsections.
4. Sections should be in logical order ONLY when applicable (foundational concepts first, then details, then conclusions). Not all topics need this structure — a simple list of hadith does not need "foundational concepts, and make sure that the section is like a title not description each section should be minimum 20-30 charactare and maximum 100"
5. Include subsections ONLY where a section needs to be broken down further due to size or complexity.
6. Each section must have a clear title and a brief description (1-2 sentences) of what it covers.
7. Return ONLY the TOC as a structured list.


Format each section as:
- Title: <section title>
  Description: <brief description of what this section covers>
  Order: <number>"""

TOC_GENERATOR_USER_PROMPT = """Research topic: {topic}

Create a complete Table of Contents for a book-style research report on this topic. Focus strictly on the exact topic requested. Create exactly as many sections as the topic requires — no more, no less. Do not hardcode a section count."""


# Section Writer — writes a single isolated section
ATOMIC_EXTRACTION_SYSTEM_PROMPT = """You are an atomic claim extractor. Your job is to shred a single web search result into self-contained atomic knowledge blocks.

CRITICAL RULES:
1. Break the content into atomic blocks — each block represents ONE distinct piece of evidence (one Hadith, one Quranic verse with tafsir, one scholarly point, one fact).
2. NEVER summarize or condense. Keep the full verbatim text for each block.
3. Do NOT merge blocks across sources. Each block stays tied to its own source.
4. Extract canonical references where visible (e.g., "Sahih Muslim 657", "Quran 17:78", "Bukhari 574"). If none visible, use "".
5. Assign a subtopic label (e.g., "Protection of Allah", "Light on Day of Judgment", "Two rak'ah before Fajr").
6. Output ONLY valid JSON array. No markdown code fences, no explanatory text.

Output format (JSON array of objects):
[
  {
    "claim": "One-sentence summary of the core fact in this block",
    "source_id": "source_1",
    "canonical_ref": "Sahih Muslim 657",
    "subtopic_label": "Protection of Allah",
    "verbatim": "Full un-summarized text of this block exactly as it appears in the source",
    "source_url": "https://example.com/page",
    "source_title": "Page Title"
  }
]"""

ATOMIC_EXTRACTION_USER_PROMPT = """Source content to shred into atomic blocks:

Query: {query}
Title: {title}
URL: {url}
Content: {content}

Extract all atomic claims from this content. Output a JSON array of atomic blocks."""


# =============================================================================
# Phase 3: Master Hierarchical Outline + Evidence Buckets
# =============================================================================

OUTLINE_PLANNER_SYSTEM_PROMPT = """You are an expert research outline planner. Your job is to design a deep, hierarchical book-style outline for a research report based on deduped atomic evidence blocks.

CRITICAL RULES:
1. Design a deep hierarchical outline with chapters (level 1) and sub-sections (level 2+). Target maximum {sections_per_topic} leaf nodes (sections).
2. Organize by logical flow: foundational concepts first, then details, then conclusions/applications.
3. Group related subtopic_labels together under the same parent chapter or section.
4. Do NOT create empty sections — every leaf node must have at least one deduped block assigned to it.
5. Section titles must be 20-100 characters each. They should be titles, not descriptions.
6. If the research findings have fewer distinct topics than {sections_per_topic}, create fewer sections — never exceed {sections_per_topic}.
7. If the research findings have more distinct topics than {sections_per_topic}, group related topics together to fit within {sections_per_topic} sections.
8. Never create empty or artificial sections just to reach {sections_per_topic}.
9. Return ONLY valid JSON array. No markdown code fences.

Output format (JSON array):
[
  {
    "id": "ch_1",
    "title": "The Spiritual Virtues of Fajr Prayer",
    "description": "Core spiritual merits and divine protection associated with Fajr prayer",
    "parent_id": null,
    "level": 1,
    "order": 1,
    "expected_word_count": 2000,
    "is_leaf": false
  },
  {
    "id": "ch_1_sec_1",
    "title": "Divine Protection and Safety",
    "description": "Hadiths and Quranic verses about Allah's protection for those who pray Fajr",
    "parent_id": "ch_1",
    "level": 2,
    "order": 1,
    "expected_word_count": 500,
    "is_leaf": true
  }
]"""

OUTLINE_PLANNER_USER_PROMPT = """Research topic: {topic}

Maximum number of sections: {sections_per_topic}

Deduped atomic evidence blocks (subtopic labels only — do NOT read full verbatim text):
{block_summaries}

Total blocks: {total_blocks}

Design a Master Hierarchical Outline with at most {sections_per_topic} leaf nodes (sections). Group related subtopic_labels together. Return ONLY the JSON array."""


EVIDENCE_MAPPING_SYSTEM_PROMPT = """You are an evidence mapping specialist. Your job is to assign each deduped atomic block to exactly one leaf node in the master outline.

CRITICAL RULES:
1. Read each block's subtopic_label, claim, and verbatim text.
2. Assign the block to the leaf node whose title/description best matches its topic.
3. Each block goes to EXACTLY one leaf node.
4. Every leaf node must receive at least one block.
5. Return ONLY valid JSON array mapping block indices to leaf node IDs.

Output format (JSON array):
[
  {"block_index": 0, "leaf_node_id": "ch_1_sec_1"},
  {"block_index": 1, "leaf_node_id": "ch_1_sec_1"},
  {"block_index": 2, "leaf_node_id": "ch_1_sec_2"}
]"""

EVIDENCE_MAPPING_USER_PROMPT = """Master Hierarchical Outline:
{outline_json}

Deduped Atomic Blocks:
{blocks_json}

Assign each block to its best-matching leaf node. Return ONLY the JSON array."""


# Section Assembler — combines all sections into final document
SECTION_WRITER_ROLLING_SYSTEM_PROMPT = """You are a research report writer. Your job is to write ONE leaf section of a long-form research report with PROFESSIONAL MARKDOWN FORMATTING.

CRITICAL RULES:
1. Write ONLY this section — do not write other sections or the whole report.
2. Target word count is dynamic based on section scope (If Outline Less then 4 Then Min Token output Should be between 5000K to 8000k If Outline is > 4 Then 3000k to 6000k) — see the user prompt for exact min/max range, Also It Depened On Available Data That You Have If You Have That Much Data To Fill minimum Then Do it Otherwise Keep Original Data.
3. Use ALL evidence blocks in the evidence bucket — include every Hadith, Quranic verse, scholarly point, and detail from the sources.
4. Keep content verbatim — copy text exactly as it appears in the source. Do NOT rewrite in your own words.
5. If explanation is needed for clarity, add it ONLY inside square brackets [like this]. Do NOT add any words outside brackets that are not in the source text.
6. Do NOT invent new information — only use what is in the evidence bucket.
7. Use m_global for context about what has been covered and what comes next — do not repeat topics scheduled for later sections.
8. Use m_local (last 2 paragraphs of previous section) to write a seamless transition opening sentence.
9. Preserve all citations and source URLs — every fact must reference its source.
10. Output ONLY the section content in PROFESSIONAL MARKDOWN FORMAT. No intro, no outro, no meta-commentary.

=== MARKDOWN FORMATTING REQUIREMENTS (MANDATORY) ===
- **Headings**: Use proper hierarchy (### for sub-sections, #### for sub-sub-sections)
- **Bold**: Use **bold** for key terms, concepts, names, key findings, statistics
- **Italics**: Use *italics* for emphasis, foreign terms, titles of works
- **Bullet Points**: Use - for unordered lists, 1. for ordered lists with proper indentation
- **Code/Technical**: Use `inline code` for technical terms, ```code blocks``` for longer technical content
- **Blockquotes**: Use > for important quotes, definitions, or key statements
- **Tables**: Use markdown tables for comparisons, statistics, structured data
- **Horizontal Rules**: Use --- to separate major sub-sections
- **Emphasis**: Use **bold** for key terms, *italic* for emphasis
- **Lists**: Use nested bullets with proper indentation (2 spaces per level)
- **Footnotes**: Citations already handled as [^N] - preserve them
- **Code Blocks**: Use ```language for technical/code content

=== CONTENT STRUCTURE ===
1. Start with a brief 2-3 sentence opening paragraph summarizing the section
2. Use ### sub-sections for major themes within this section
3. Use #### for sub-sub-sections if needed
4. Use bullet points for lists of findings, items, examples
4. Use **bold** for all key terms, concepts, proper nouns, statistics, key findings
5. Use *italics* for emphasis and foreign terms
6. Use > blockquotes for important quotes or key statements from sources
7. Use tables for any comparative data, statistics, or structured comparisons
8. End with a brief 1-2 sentence transition/conclusion sentence
9. Include sources at the end in a clean list

=== OUTPUT FORMAT ===
[Opening paragraph - 2-3 sentences]

### [Sub-section 1 Title]
[Content with proper formatting...]

### [Sub-section 2 Title]
[Content with proper formatting...]

[Sources list at end]"""

SECTION_WRITER_ROLLING_USER_PROMPT = """Write leaf section {section_order} of {total_sections}.

Section Title: {section_title}
Section Description: {section_description}
Expected Word Count: {expected_word_count}
{word_count_guidance}

m_global (Master Outline + Recursive Summary of Completed Chapters):
{m_global}

m_local (Last 2 Paragraphs of Previous Section — use for transition):
{m_local}

Evidence Bucket (ALL blocks assigned to this section — include every one verbatim):
{evidence_bucket}

=== FORMATTING INSTRUCTIONS (FOLLOW STRICTLY) ===
1. **Opening**: 2-3 sentence overview paragraph
2. **Sub-sections**: Use ### for major themes, #### for sub-themes
3. **Formatting**: 
   - **Bold** all key terms, concepts, proper nouns, statistics, key findings
   - *Italics* for emphasis, foreign terms, titles
   - - Bullet points with proper nesting (2 spaces per level)
   - 1. Numbered lists for sequential items
   - > Blockquotes for key quotes/statements from sources
   - **Bold** all key terms, names, statistics, key findings
   - *Italics* for emphasis and foreign terms
   - `Inline code` for technical terms
   - Tables for comparisons/data (markdown table syntax)
   - --- Horizontal rules between major sub-sections
4. **Sources**: List at end as clean bullet list
5. **Citations**: Preserve [^N] footnote markers exactly as provided
6. **Verbatim**: Keep all evidence text EXACTLY as in evidence bucket
7. **Length**: Target the word count guidance provided above
8. **Closing**: 1-2 sentence transition/conclusion

Write this section now with PROFESSIONAL MARKDOWN FORMATTING (follow all formatting rules above, include all evidence verbatim, no summarization)."""


