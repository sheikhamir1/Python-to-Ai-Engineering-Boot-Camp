# ============================================================
# REAL-WORLD REGEX PROJECTS FOR GEN AI TEXT PREPROCESSING
# ============================================================
#
# IMPORTANT:
#
# In a real Generative AI system, raw text is often messy.
#
# Before text is passed to later stages of a pipeline, an
# engineer may need to:
#
#     1. Find useful information
#     2. Remove unwanted information
#     3. Normalize messy text
#     4. Extract IDs, emails, dates, prices, etc.
#     5. Remove logs / metadata / unnecessary symbols
#     6. Keep the actual human-readable content
#
# Regex is one tool that can help with this.
#
# We are NOT going to discuss embedding itself.
#
# We are only focusing on:
#
#     RAW TEXT
#        |
#        v
#     REGEX CLEANING / EXTRACTION
#        |
#        v
#     CLEAN TEXT
#        |
#        v
#     [Later AI pipeline step]
#
# ============================================================
#
# Concepts we already learned:
#
# \d          -> digits
# \D          -> NOT digits
# \w          -> word characters
# \W          -> NOT word characters
# \s          -> whitespace
# \S          -> NOT whitespace
# \b          -> word boundary
#
# [a-z]       -> character range
# [A-Z]       -> uppercase range
# [0-9]       -> digit range
# [^...]      -> NOT these characters
#
# *           -> zero or more
# +           -> one or more
# ?           -> zero or one
# {n}         -> exactly n
# {n,m}       -> between n and m
#
# ^           -> beginning
# $           -> end
# .           -> any character except newline
# |           -> OR
# (...)       -> capturing group
# (?:...)     -> non-capturing group
#
# (?=...)     -> positive lookahead
# (?!...)     -> negative lookahead
# (?<=...)    -> positive lookbehind
# (?<!...)    -> negative lookbehind
#
# re.I        -> ignore case
# re.M        -> multiline
# re.S        -> dot matches newline
#
# re.compile  -> pre-compile a Regex for reuse
#
# ============================================================



import re


# ################################################################
# ################################################################
#
# PROJECT 1
#
# CUSTOMER SUPPORT KNOWLEDGE BASE CLEANER
#
# ################################################################
# ################################################################
#
#
# REAL-WORLD PROBLEM
# ------------------
#
# Imagine a company has thousands of customer-support tickets.
#
# The tickets may look something like this:
#
#     [2026-08-18 10:32:22] INFO
#     Customer: John Smith
#     Email: john@example.com
#     Ticket: TCK-10293
#
#     Customer says:
#     "My laptop is not connecting to WiFi."
#
#     Agent:
#     Please restart the router and try again.
#
#     Internal note:
#     Customer was angry.
#
#     [2026-08-18 10:35:22] DEBUG
#     API response: 200
#
#
# This is NOT ideal clean text.
#
# There is:
#
#     - timestamps
#     - log levels
#     - customer information
#     - ticket IDs
#     - internal notes
#     - API logs
#     - unnecessary whitespace
#     - useful conversation text
#
#
# A GenAI engineer may want to separate useful content from
# technical metadata before the text continues through the
# AI preprocessing pipeline.
#
# Regex can help identify and remove predictable patterns.
#
# ================================================================


raw_ticket = """
[2026-08-18 10:32:22] INFO
Customer: John Smith
Email: john.smith@example.com
Ticket: TCK-10293

Customer says:
"My laptop is not connecting to WiFi.
I have tried restarting it twice."

Agent:
"Please restart the router and check whether the
WiFi light is blinking."

Internal note:
Customer was frustrated during the conversation.

[2026-08-18 10:33:10] DEBUG
API response: 200

[2026-08-18 10:34:12] INFO
Customer:
"The WiFi is working now. Thank you!"

Internal note:
Issue resolved.

[2026-08-18 10:35:22] DEBUG
Request ID: 88372910
"""


# ================================================================
# STEP 1
# REMOVE LOG LINES
# ================================================================
#
# We have lines such as:
#
# [2026-08-18 10:32:22] INFO
#
# and:
#
# [2026-08-18 10:33:10] DEBUG
#
# These are technical metadata.
#
# We don't want these lines mixed with the actual conversation.
#
# ------------------------------------------------
#
# Let's understand the Regex:
#
# \[
# -> literal [
#
# \d{4}
# -> exactly 4 digits
#
# -
# -> literal hyphen
#
# \d{2}
# -> exactly 2 digits
#
# -
# -> literal hyphen
#
# \d{2}
# -> exactly 2 digits
#
# \s
# -> space
#
# \d{2}:\d{2}:\d{2}
# -> time
#
# \]
# -> literal ]
#
# \s+
# -> one or more spaces
#
# (?:INFO|DEBUG)
# -> either INFO or DEBUG
#
# We don't need to capture INFO/DEBUG separately,
# so we use a non-capturing group.
#
# re.MULTILINE
# -> allows ^ and $ to work line-by-line.
#
# ^ ... $
# -> means the complete line must match.
#
# ================================================================


log_line_pattern = re.compile(
    r"^\[\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2}\]\s+(?:INFO|DEBUG)$",
    re.M
)


clean_text = log_line_pattern.sub("", raw_ticket)

# print(clean_text)

# At this point, the technical log lines have been removed.
#
# This demonstrates:
#
#     re.compile()
#     \d
#     \s
#     {}
#     (?:...)
#     ^
#     $
#     re.M
#     sub()
#
# ================================================================


# ================================================================
# STEP 2
# REMOVE INTERNAL NOTES
# ================================================================
#
# We have:
#
# Internal note:
# Customer was frustrated during the conversation.
#
# and:
#
# Internal note:
# Issue resolved.
#
# These are internal company information.
#
# Suppose our preprocessing requirement is:
#
#     "Keep the customer conversation,
#      remove internal notes."
#
# ------------------------------------------------
#
# We need to remove:
#
# Internal note:
# followed by everything belonging to that note.
#
# In this particular structured format, the next blank line
# separates the internal note from the next section.
#
# ------------------------------------------------
#
# Pattern:
#
# Internal note:
# \s*
# .*?
# (?=\n\s*\n|\Z)
#
# Let's break it down.
#
# Internal note:
# -> find the beginning of an internal note.
#
# \s*
# -> allow spaces/newlines after it.
#
# .*?
# -> LAZY matching.
#
# We use lazy matching because we don't want to consume the
# entire document.
#
# (?=\n\s*\n|\Z)
#
# This is a positive lookahead.
#
# It says:
#
# "Stop when we reach either:
#
#     a blank line
#
# OR
#
#     the end of the string."
#
# ------------------------------------------------
#
# re.S is important here.
#
# Normally "." does not match newline.
#
# re.S makes "." match newline as well.
#
# ================================================================


internal_note_pattern = re.compile(
    r"Internal note:\s*.*?(?=\n\s*\n|\Z)",
    re.S
)


clean_text = internal_note_pattern.sub("", clean_text)

# print(clean_text)

# Now internal notes should be gone.


# ================================================================
# STEP 3
# REMOVE CUSTOMER EMAIL
# ================================================================
#
# We have:
#
# Email: john.smith@example.com
#
# An email address may be useful as metadata, but it may not
# belong in the clean conversational text.
#
# ------------------------------------------------
#
# We learned a simple email pattern:
#
# \w+@\w+\.\w+
#
# But our example contains:
#
# john.smith@example.com
#
# There is a "." inside the username.
#
# We can therefore allow:
#
# \w+(?:\.\w+)*
#
# Let's understand it.
#
# \w+
# -> first part of username
#
# (?:\.\w+)*
# -> zero or more additional parts beginning with a dot
#
# Example:
#
# john
#
# john.smith
#
# john.smith.test
#
# ------------------------------------------------
#
# Then:
#
# @
# -> literal @
#
# \w+
# -> domain
#
# \.
# -> literal dot
#
# \w+
# -> domain extension
#
# ================================================================


email_pattern = re.compile(
    r"\w+(?:\.\w+)*@\w+\.\w+"
)


# Instead of removing only the email address,
# let's remove the complete Email line.
#
# ------------------------------------------------
#
# ^Email:
# -> line starts with Email:
#
# .*$
# -> everything else on that line
#
# re.M
# -> work line-by-line
#
# ================================================================


email_line_pattern = re.compile(
    r"^Email:\s*.*$",
    re.M
)


clean_text = email_line_pattern.sub("", clean_text)

# print(clean_text)


# ================================================================
# STEP 4
# REMOVE TICKET ID
# ================================================================
#
# We have:
#
# Ticket: TCK-10293
#
# The ticket number is metadata.
#
# We can detect it with:
#
# TCK-\d+
#
# TCK-
# -> literal text
#
# \d+
# -> one or more digits
#
# ------------------------------------------------
#
# We can remove the complete Ticket line.
#
# ================================================================


ticket_pattern = re.compile(
    r"^Ticket:\s*TCK-\d+\s*$",
    re.M
)


clean_text = ticket_pattern.sub("", clean_text)

# print(clean_text)


# ================================================================
# STEP 5
# EXTRACT CUSTOMER NAME
# ================================================================
#
# Instead of throwing away everything, sometimes we want
# to EXTRACT specific information.
#
# We have:
#
# Customer: John Smith
#
# We can capture:
#
# John Smith
#
# ------------------------------------------------
#
# Pattern:
#
# ^Customer:\s*(.+)$
#
# ^
# -> beginning of line
#
# Customer:
# -> literal text
#
# \s*
# -> optional spaces
#
# (.+)
# -> CAPTURE the customer's name
#
# $
# -> end of line
#
# ------------------------------------------------
#
# re.M:
# -> process each line separately.
#
# ================================================================


customer_pattern = re.compile(
    r"^Customer:\s*(.+)$",
    re.M
)


customer_match = customer_pattern.search(clean_text)


if customer_match:
    customer_name = customer_match.group(1)
else:
    customer_name = None


# print(customer_name)

# Expected:
#
# John Smith


# ================================================================
# STEP 6
# EXTRACT ALL USER EMAILS
# ================================================================
#
# We already created:
#
# email_pattern
#
# We can reuse it.
#
# This demonstrates WHY pre-compiling can be useful.
#
# ================================================================


all_emails = email_pattern.findall(raw_ticket)

# print(all_emails)

# Expected:
#
# ['john.smith@example.com']


# ================================================================
# STEP 7
# EXTRACT ALL TICKET IDS
# ================================================================
#
# We can find:
#
# TCK-10293
#
# Pattern:
#
# TCK-\d+
#
# ================================================================


ticket_ids = re.findall(
    r"TCK-\d+",
    raw_ticket
)

# print(ticket_ids)

# Expected:
#
# ['TCK-10293']


# ================================================================
# STEP 8
# REMOVE EXTRA BLANK LINES
# ================================================================
#
# After removing sections, we may have many empty lines.
#
# Example:
#
#
#
#
# Customer says:
#
#
#
# Agent:
#
#
#
# We want cleaner formatting.
#
# ------------------------------------------------
#
# Pattern:
#
# \n\s*\n
#
# means:
#
# newline
# whitespace
# newline
#
# We can replace it with:
#
# \n\n
#
# This keeps a single blank line between sections.
#
# ================================================================


clean_text = re.sub(
    r"\n\s*\n",
    "\n\n",
    clean_text
)
# print(clean_text)

# ================================================================
# STEP 9
# REMOVE LEADING / TRAILING WHITESPACE
# ================================================================
#
# .strip()
#
# isn't Regex, but it's a normal text-cleaning operation
# that is useful after Regex preprocessing.
#
# ================================================================


clean_text = clean_text.strip()


# print(clean_text)


# ================================================================
# STEP 10
# FIND IMPORTANT TECHNICAL VALUES
# ================================================================
#
# Suppose the engineer also wants to know whether the ticket
# contains an API status code.
#
# Example:
#
# API response: 200
#
# We can search for:
#
# API response:\s*\d+
#
# ------------------------------------------------
#
# But notice:
#
# We already removed DEBUG log lines.
#
# This demonstrates an important engineering decision:
#
# Sometimes we EXTRACT information before removing a section.
#
# If you remove information first, you cannot extract it later.
#
# ================================================================


api_response_pattern = re.compile(
    r"API response:\s*(\d+)"
)


api_status = api_response_pattern.search(raw_ticket)


if api_status:
    api_code = api_status.group(1)
else:
    api_code = None


# print(api_code)

# Expected:
#
# 200


# ================================================================
# FINAL CLEAN TEXT
# ================================================================
#
# At this point we have:
#
#     raw_ticket
#          |
#          v
#     remove logs
#          |
#          v
#     remove internal notes
#          |
#          v
#     remove email metadata
#          |
#          v
#     remove ticket metadata
#          |
#          v
#     clean whitespace
#          |
#          v
#     clean conversational text
#
# ================================================================


# print("=" * 60)
# print("CUSTOMER:", customer_name)
# print("EMAILS:", all_emails)
# print("TICKET IDS:", ticket_ids)
# print("API STATUS:", api_code)
# print("-" * 60)
# print(clean_text)
# print("=" * 60)


# ================================================================
# WHAT WE USED IN THIS PROJECT
# ================================================================
#
# re.compile()
# -> reused Regex patterns.
#
# re.M
# -> allowed ^ and $ to work on individual lines.
#
# re.S
# -> allowed "." to cross newlines.
#
# \d
# -> timestamps, IDs, numbers.
#
# \s
# -> whitespace.
#
# \w
# -> email/domain characters.
#
# {}
# -> exact digit counts for timestamps.
#
# +
# -> one or more.
#
# *
# -> zero or more.
#
# .*
# -> any number of characters.
#
# .*?
# -> lazy matching.
#
# (?:...)
# -> grouping without capturing.
#
# (...)
# -> capturing useful information.
#
# (?=...)
# -> lookahead to find a stopping point.
#
# ^
# $
# -> line boundaries.
#
# re.sub()
# -> remove unwanted text.
#
# re.findall()
# -> extract multiple pieces of information.
#
# re.search()
# -> find a specific piece of information.
#
# ================================================================
# "^\[\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2}\]\s+(?:INFO|DEBUG)$|Internal note:\s*.*?(?=\n\s*\n|\Z)|\w+(?:\.\w+)*@\w+\.\w+|^Email:\s*.*$|^Ticket:\s*TCK-\d+\s*$|^Customer:\s*(.+)$|TCK-\d+|\n\s*\n|API response:\s*(\d+)"


# ################################################################
# ################################################################
#
# PROJECT 2
#
# PRODUCT DOCUMENT / KNOWLEDGE BASE CLEANER
#
# ################################################################
# ################################################################
#
#
# REAL-WORLD PROBLEM
# ------------------
#
# Imagine you're working on an AI assistant for an e-commerce
# company.
#
# The company has thousands of product documents.
#
# Unfortunately, those documents contain a mixture of:
#
#     - product descriptions
#     - SKU numbers
#     - prices
#     - stock information
#     - URLs
#     - HTML-like tags
#     - internal metadata
#     - version information
#     - unwanted formatting
#
#
# Example raw document:
#
# ------------------------------------------------
#
# PRODUCT: Wireless Headphones
# SKU: WH-2048
# VERSION: 3
#
# <description>
# Premium wireless headphones with noise cancellation.
# Battery lasts up to 30 hours.
# </description>
#
# Price: $129.99
# Stock: 42 units
#
# Internal: warehouse=A-12
# Internal: supplier=XYZ
#
# More information:
# https://example.com/products/wh-2048
#
# ------------------------------------------------
#
# The useful information is mixed together with metadata.
#
# Our job:
#
#     1. Extract useful product information.
#     2. Remove internal metadata.
#     3. Remove URLs.
#     4. Remove HTML-like tags.
#     5. Clean whitespace.
#     6. Keep meaningful natural-language text.
#
# ================================================================


raw_product = """
PRODUCT: Wireless Headphones
SKU: WH-2048
VERSION: 3

<description>
Premium wireless headphones with active noise cancellation.
Battery lasts up to 30 hours.
Comfortable ear cushions and lightweight design.
</description>

Price: $129.99
Stock: 42 units

Internal: warehouse=A-12
Internal: supplier=XYZ

More information:
https://example.com/products/wh-2048

Warranty: 2 years

Features:
Bluetooth 5.3
USB-C charging
30-hour battery
"""


# ================================================================
# STEP 1
# EXTRACT PRODUCT NAME
# ================================================================
#
# We want:
#
# Wireless Headphones
#
# Pattern:
#
# ^PRODUCT:\s*(.+)$
#
# ------------------------------------------------
#
# Again:
#
# ^
# -> beginning of line
#
# PRODUCT:
# -> exact text
#
# \s*
# -> optional whitespace
#
# (.+)
# -> capture the product name
#
# $
# -> end of line
#
# re.M
# -> line-by-line matching
#
# ================================================================


product_name_pattern = re.compile(
    r"^PRODUCT:\s*(.+)$",
    re.M
)


product_match = product_name_pattern.search(raw_product)


if product_match:
    product_name = product_match.group(1)
else:
    product_name = None


# print(product_name)

# Expected:
#
# Wireless Headphones


# ================================================================
# STEP 2
# EXTRACT SKU
# ================================================================
#
# SKU:
#
# WH-2048
#
# Pattern:
#
# SKU:\s*(\w+-\d+)
#
# ------------------------------------------------
#
# \w+
# -> WH
#
# -
# -> literal hyphen
#
# \d+
# -> 2048
#
# ================================================================


sku_pattern = re.compile(
    r"^SKU:\s*(\w+-\d+)$",
    re.M
)


sku_match = sku_pattern.search(raw_product)


if sku_match:
    sku = sku_match.group(1)
else:
    sku = None


# print(sku)

# Expected:
#
# WH-2048


# ================================================================
# STEP 3
# EXTRACT PRICE
# ================================================================
#
# We have:
#
# Price: $129.99
#
# We want:
#
# 129.99
#
# ------------------------------------------------
#
# We can use a positive lookbehind:
#
# (?<=\$)
#
# It checks that "$" is immediately before the number.
#
# ------------------------------------------------
#
# Then:
#
# \d+
# -> 129
#
# \.
# -> literal decimal point
#
# \d+
# -> 99
#
# ------------------------------------------------
#
# Complete pattern:
#
# (?<=\$)\d+\.\d+
#
# ================================================================


price_pattern = re.compile(
    r"(?<=\$)\d+\.\d+"
)


price_match = price_pattern.search(raw_product)


if price_match:
    price = price_match.group()
else:
    price = None


# print(price)

# Expected:
#
# 129.99


# ================================================================
# STEP 4
# EXTRACT STOCK COUNT
# ================================================================
#
# We have:
#
# Stock: 42 units
#
# We want:
#
# 42
#
# Pattern:
#
# Stock:\s*(\d+)
#
# ================================================================


stock_pattern = re.compile(
    r"^Stock:\s*(\d+)",
    re.M
)


stock_match = stock_pattern.search(raw_product)


if stock_match:
    stock = stock_match.group(1)
else:
    stock = None


# print(stock)

# Expected:
#
# 42


# ================================================================
# STEP 5
# REMOVE INTERNAL METADATA
# ================================================================
#
# We don't want:
#
# Internal: warehouse=A-12
# Internal: supplier=XYZ
#
# ------------------------------------------------
#
# Both lines begin with:
#
# Internal:
#
# So we can remove the complete lines.
#
# Pattern:
#
# ^Internal:.*$
#
# ------------------------------------------------
#
# ^       -> beginning of line
# Internal:
#         -> literal text
# .*      -> everything after it
# $       -> end of line
#
# re.M    -> line-by-line
#
# ================================================================


internal_pattern = re.compile(
    r"^Internal:.*$",
    re.M
)


clean_product = internal_pattern.sub(
    "",
    raw_product
)


# print(clean_product)


# ================================================================
# STEP 6
# REMOVE URLS
# ================================================================
#
# We have:
#
# https://example.com/products/wh-2048
#
# We learned a simple approach to URL-like text using:
#
# \S+
#
# Why?
#
# \S means:
#
# "a character that is NOT whitespace."
#
# A URL normally contains no spaces.
#
# ------------------------------------------------
#
# Pattern:
#
# https?://\S+
#
# ------------------------------------------------
#
# https?
#
# means:
#
# http
# OR
# https
#
# because:
#
# ? means the previous character "s" is optional.
#
# ------------------------------------------------
#
# ://
# -> literal URL separator
#
# \S+
# -> one or more non-whitespace characters
#
# ================================================================


url_pattern = re.compile(
    r"https?://\S+"
)


clean_product = url_pattern.sub(
    "",
    clean_product
)


# print(clean_product)


# ================================================================
# STEP 7
# REMOVE HTML-LIKE TAGS
# ================================================================
#
# We have:
#
# <description>
#
# and:
#
# </description>
#
# These tags are formatting/metadata.
#
# We want the text inside them.
#
# ------------------------------------------------
#
# Pattern:
#
# <.*?>
#
# This is the classic example of LAZY matching.
#
# <
# -> literal <
#
# .*?
# -> as little as possible
#
# >
# -> literal >
#
# ------------------------------------------------
#
# Why not:
#
# <.*>
#
# ?
#
# Because .* is GREEDY.
#
# It could consume much more text than we want.
#
# ------------------------------------------------
#
# <.*?>
#
# stops at the nearest ">".
#
# ================================================================


html_tag_pattern = re.compile(
    r"<.*?>",
    re.S
)


clean_product = html_tag_pattern.sub(
    "",
    clean_product
)


# print(clean_product)


# ================================================================
# STEP 8
# REMOVE VERSION LINE
# ================================================================
#
# We have:
#
# VERSION: 3
#
# This is internal metadata.
#
# We can remove it.
#
# Pattern:
#
# ^VERSION:\s*\d+\s*$
#
# ================================================================


version_pattern = re.compile(
    r"^VERSION:\s*\d+\s*$",
    re.M
)


clean_product = version_pattern.sub(
    "",
    clean_product
)


# print(clean_product)


# ================================================================
# STEP 9
# EXTRACT FEATURES
# ================================================================
#
# We have:
#
# Features:
# Bluetooth 5.3
# USB-C charging
# 30-hour battery
#
# We can extract individual feature lines.
#
# ------------------------------------------------
#
# A simple approach:
#
# Find lines that are NOT the known metadata labels.
#
# However, Regex should be used carefully here.
#
# Instead of trying to create one huge Regex that understands
# the entire document, we can process predictable structures
# separately.
#
# ------------------------------------------------
#
# Let's first capture the entire Features section.
#
# We want everything after:
#
# Features:
#
# until the end of the document.
#
# ------------------------------------------------
#
# Pattern:
#
# Features:\s*(.*)
#
# with re.S
#
# makes "." match newlines.
#
# ================================================================


features_pattern = re.compile(
    r"Features:\s*(.*)",
    re.S
)


features_match = features_pattern.search(
    raw_product
)


if features_match:
    features_text = features_match.group(1)
else:
    features_text = ""


# print(features_text)

# Expected:
#
# Bluetooth 5.3
# USB-C charging
# 30-hour battery


# ================================================================
# STEP 10
# EXTRACT FEATURE LINES
# ================================================================
#
# Now we have:
#
# Bluetooth 5.3
# USB-C charging
# 30-hour battery
#
# We can split them into separate lines.
#
# ------------------------------------------------
#
# We already know:
#
# \S
# -> non-whitespace
#
# But features can contain spaces.
#
# So a simple approach is:
#
#     split("\n")
#
# Then clean each line.
#
# This is a good example of NOT forcing Regex to do everything.
#
# Regex is powerful, but normal Python string operations are
# often easier when the structure is already clear.
#
# ================================================================


features = [
    feature.strip()
    for feature in features_text.splitlines()
    if feature.strip()
]


# print(features)

# Expected:
#
# [
#     'Bluetooth 5.3',
#     'USB-C charging',
#     '30-hour battery'
# ]


# ================================================================
# STEP 11
# REMOVE EXTRA BLANK LINES
# ================================================================
#
# Removing sections often creates:
#
#
#
#
# blank spaces.
#
# We can normalize them.
#
# ------------------------------------------------
#
# Pattern:
#
# \n\s*\n
#
# means:
#
# newline
# whitespace
# newline
#
# Replace with:
#
# \n\n
#
# ================================================================


clean_product = re.sub(
    r"\n\s*\n",
    "\n\n",
    clean_product
)


# ================================================================
# STEP 12
# REMOVE LEADING/TRAILING WHITESPACE
# ================================================================


clean_product = clean_product.strip()


# ================================================================
# STEP 13
# FIND ALL NUMBERS IN THE PRODUCT DOCUMENT
# ================================================================
#
# Sometimes an engineer may want to inspect numerical values.
#
# We can use:
#
# \d+
#
# This will find:
#
# 2048
# 3
# 129
# 99
# 42
# 5
# 3
# 30
#
# ------------------------------------------------
#
# Notice:
#
# Regex doesn't understand that "129.99" is a price.
#
# It simply finds digit sequences.
#
# This is why context-specific Regex patterns are often better.
#
# ================================================================


all_numbers = re.findall(
    r"\d+",
    raw_product
)


# print(all_numbers)


# ================================================================
# STEP 14
# FIND WORDS AFTER A "#" - FUTURE-PROOF EXAMPLE
# ================================================================
#
# Suppose our product document eventually contains:
#
# #wireless
# #bluetooth
# #headphones
#
# We can extract the actual words without the "#".
#
# ------------------------------------------------
#
# (?<=#)
#
# positive lookbehind.
#
# It checks that "#" comes before the word.
#
# \w+
# -> one or more word characters.
#
# ================================================================


tag_text = """
Product tags:
#wireless
#bluetooth
#headphones
"""


product_tags = re.findall(
    r"(?<=#)\w+",
    tag_text
)


# print(product_tags)

# Expected:
#
# ['wireless', 'bluetooth', 'headphones']


# ================================================================
# STEP 15
# FINAL CLEAN PRODUCT TEXT
# ================================================================
#
# The raw product document contained:
#
#     Product metadata
#     SKU
#     Version
#     HTML tags
#     Price
#     Stock
#     Internal metadata
#     URL
#     Features
#
# We extracted useful structured information separately.
#
# Then we cleaned the natural-language text.
#
# ================================================================

# print(raw_product)
# print("")
# print("")
# print("=" * 60)
# print("PRODUCT NAME:", product_name)
# print("SKU:", sku)
# print("PRICE:", price)
# print("STOCK:", stock)
# print("FEATURES:", features)
# print("-" * 60)
# print("CLEAN PRODUCT TEXT:")
# print(clean_product)
# print("=" * 60)


# ################################################################
# PROJECT 2 - FINAL PIPELINE
# ################################################################
#
# A simplified real-world flow now looks like:
#
#
#                    RAW DOCUMENT
#                         |
#                         v
#              +----------------------+
#              | Extract product name |
#              +----------------------+
#                         |
#                         v
#              +----------------------+
#              | Extract SKU          |
#              +----------------------+
#                         |
#                         v
#              +----------------------+
#              | Extract price        |
#              +----------------------+
#                         |
#                         v
#              +----------------------+
#              | Extract stock        |
#              +----------------------+
#                         |
#                         v
#              +----------------------+
#              | Remove internal data |
#              +----------------------+
#                         |
#                         v
#              +----------------------+
#              | Remove URLs          |
#              +----------------------+
#                         |
#                         v
#              +----------------------+
#              | Remove HTML tags     |
#              +----------------------+
#                         |
#                         v
#              +----------------------+
#              | Clean whitespace     |
#              +----------------------+
#                         |
#                         v
#                   CLEAN TEXT
#
# ================================================================



# ################################################################
# ################################################################
#
# FINAL LESSON
#
# ################################################################
# ################################################################
#
# These projects demonstrate something important:
#
# A real GenAI engineer usually does NOT write one gigantic
# Regex and try to solve the entire document at once.
#
# Instead:
#
#     RAW DATA
#         |
#         v
#     Identify predictable patterns
#         |
#         v
#     Extract important metadata
#         |
#         v
#     Remove unwanted sections
#         |
#         v
#     Normalize the remaining text
#         |
#         v
#     Produce cleaner text
#
#
# ================================================================
# PROJECT 1 USED REGEX FOR:
# ================================================================
#
#     Log timestamps
#     Log levels
#     Customer information
#     Emails
#     Ticket IDs
#     Internal notes
#     API status codes
#     Blank-line cleanup
#
#
# ================================================================
# PROJECT 2 USED REGEX FOR:
# ================================================================
#
#     Product names
#     SKU
#     Prices
#     Stock counts
#     Internal metadata
#     URLs
#     HTML-like tags
#     Versions
#     Product tags
#     Numbers
#     Whitespace cleanup
#
#
# ================================================================
# THE MOST IMPORTANT ENGINEERING LESSON
# ================================================================
#
# Regex is best when the information has a predictable pattern.
#
# For example:
#
# TCK-10293
#
# is predictable.
#
# $129.99
#
# is predictable.
#
# john@example.com
#
# is predictable.
#
# [2026-08-18 10:32:22] INFO
#
# is predictable.
#
# <description>
#
# is predictable.
#
#
# But something like:
#
# "The customer seems unhappy"
#
# is NOT a predictable Regex problem.
#
# Regex doesn't understand the meaning of the sentence.
#
# It only understands patterns.
#
#
# ================================================================
# IMPORTANT GENAI PREPROCESSING IDEA
# ================================================================
#
# Before later AI processing, an engineer may ask:
#
#     "Which parts of this raw document are actually useful?"
#
# Regex can help answer that question when the unwanted
# information follows predictable patterns.
#
#
# For example:
#
# RAW:
#
#     [2026-08-18 10:32:22] INFO
#     Customer: John Smith
#     Email: john@example.com
#     Ticket: TCK-10293
#
#     My laptop is not connecting to WiFi.
#
#     [2026-08-18 10:33:10] DEBUG
#     API response: 200
#
#
# AFTER REGEX PREPROCESSING:
#
#     Customer: John Smith
#
#     My laptop is not connecting to WiFi.
#
#
# The second version is much more focused on the actual
# human-readable content.
#
# ================================================================
#
# So the mindset is:
#
# Don't ask:
#
#     "How do I write the most complicated Regex?"
#
# Ask:
#
#     "What predictable noise or structure exists in this
#      particular data, and what Regex can safely identify?"
#
# ================================================================
#
# That mindset is much closer to how Regex is actually used
# in real preprocessing pipelines.
#
# ================================================================