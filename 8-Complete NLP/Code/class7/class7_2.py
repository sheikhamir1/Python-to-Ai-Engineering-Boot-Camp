# ============================================================
# PYTHON REGEX - 4 MORE IMPORTANT CONCEPTS
# ============================================================
#
# In this file we will learn:
#
# 1. Pre-compiling Regex
# 2. Lazy vs. Greedy Matching
# 3. Non-Capturing Groups
# 4. Lookaheads and Lookbehinds
#
# These are more advanced Regex concepts.
#
# Don't try to memorize everything at once.
# Understand WHAT problem each one solves.
#
# ============================================================


import re


# ============================================================
# 1. PRE-COMPILING REGEX
# ============================================================
#
# Normally, we write:
#
# re.search(r"\d+", text)
#
# or:
#
# re.findall(r"\d+", text)
#
# every time we want to use a Regex pattern.
#
# ------------------------------------------------------------
#
# If you are going to use the SAME Regex pattern many times,
# you can compile it first.
#
# Example:
#
# pattern = re.compile(r"\d+")
#
# Now "pattern" contains the compiled Regex.
#
# Then you can use:
#
# pattern.search(...)
# pattern.findall(...)
# pattern.split(...)
# pattern.sub(...)
#
# ------------------------------------------------------------
#
# Think of it like:
#
# Normal:
#
# "Python, please prepare this Regex pattern."
# "Python, please use it."
#
# Again:
#
# "Python, please prepare this Regex pattern."
# "Python, please use it."
#
# ------------------------------------------------------------
#
# Pre-compiling:
#
# "Python, prepare this Regex pattern once."
#
# Then:
#
# "Use the already prepared pattern many times."
#
# ------------------------------------------------------------
#
# This can be useful when the same Regex is used repeatedly,
# especially in larger programs.
#
# ============================================================


# ------------------------------------------------------------
# EXAMPLE 1 - COMPILE A NUMBER PATTERN
# ------------------------------------------------------------

number_pattern = re.compile(r"\d+")

text = "I have 25 apples."

result = number_pattern.search(text)

# print(result.group() if result else None)

# Expected:
# 25
#
# Notice that we didn't write:
#
# re.search(r"\d+", text)
#
# Instead, we created the pattern first:
#
# number_pattern = re.compile(r"\d+")
#
# Then:
#
# number_pattern.search(text)


# ------------------------------------------------------------
# EXAMPLE 2 - USE THE SAME COMPILED PATTERN MULTIPLE TIMES
# ------------------------------------------------------------

number_pattern = re.compile(r"\d+")

text1 = "I have 10 apples."
text2 = "I have 20 oranges."
text3 = "I have 30 bananas."

numbers1 = number_pattern.findall(text1)
numbers2 = number_pattern.findall(text2)
numbers3 = number_pattern.findall(text3)

# print(numbers1)
# print(numbers2)
# print(numbers3)

# Expected:
#
# ['10']
# ['20']
# ['30']
#
# We created the Regex only once:
#
# number_pattern = re.compile(r"\d+")
#
# Then reused it three times.


# ------------------------------------------------------------
# EXAMPLE 3 - COMPILE AN EMAIL PATTERN
# ------------------------------------------------------------

email_pattern = re.compile(r"\w+@\w+\.\w+")

text = """
john@gmail.com
alice@yahoo.com
bob@example.org
"""

emails = email_pattern.findall(text)

# print(emails)

# Expected:
#
# ['john@gmail.com',
#  'alice@yahoo.com',
#  'bob@example.org']


# ------------------------------------------------------------
# EXAMPLE 4 - COMPILED PATTERN WITH A FLAG
# ------------------------------------------------------------
#
# You can also provide flags when compiling.
#
# ------------------------------------------------------------

python_pattern = re.compile(r"python", re.IGNORECASE)

text = "Python PYTHON python"

matches = python_pattern.findall(text)

# print(matches)

# Expected:
#
# ['Python', 'PYTHON', 'python']
#
# Because re.IGNORECASE was included when the pattern
# was compiled.


# ============================================================
# WHEN SHOULD YOU PRE-COMPILE?
# ============================================================
#
# If you're only using a Regex once:
#
# re.search(r"\d+", text)
#
# is perfectly fine.
#
# ------------------------------------------------------------
#
# If you're using the SAME pattern repeatedly:
#
# pattern = re.compile(r"\d+")
#
# is a cleaner approach.
#
# ------------------------------------------------------------
#
# IMPORTANT:
#
# You don't HAVE to compile every Regex.
#
# Use it when you have a reason to reuse the same pattern.
#
# ============================================================



# ============================================================
# 2. LAZY VS GREEDY MATCHING
# ============================================================
#
# This is one of the most important Regex concepts.
#
# ------------------------------------------------------------
#
# GREEDY:
#
# Regex normally tries to match as MUCH as possible.
#
# Examples:
#
# *
# +
# {n,m}
#
# are normally greedy.
#
# ------------------------------------------------------------
#
# LAZY:
#
# A lazy quantifier tries to match as LITTLE as possible.
#
# You make a quantifier lazy by adding:
#
# ?
#
# Examples:
#
# *?
# +?
# {n,m}?
#
# ------------------------------------------------------------
#
# Simple way to remember:
#
# GREEDY:
# "Give me as much as you can."
#
# LAZY:
# "Give me as little as you can."
#
# ============================================================


# ------------------------------------------------------------
# EXAMPLE 1 - GREEDY *
# ------------------------------------------------------------
#
# We have:
#
# <h1>Hello</h1><h1>World</h1>
#
# We want to see what:
#
# <.*>
#
# does.
#
# ------------------------------------------------------------

text = "<h1>Hello</h1><h1>World</h1>"

result = re.search(r"<.*>", text)

# print(result.group() if result else None)

# Expected:
#
# <h1>Hello</h1><h1>World</h1>
#
# WHY?
#
# .* is GREEDY.
#
# It tries to consume as much as possible while still
# allowing the final ">" to match.
#
# So it goes from the FIRST "<"
# all the way to the LAST ">".


# ------------------------------------------------------------
# EXAMPLE 2 - LAZY *?
# ------------------------------------------------------------
#
# Now use:
#
# <.*?>
#
# The ? after * makes it LAZY.
#
# ------------------------------------------------------------

text = "<h1>Hello</h1><h1>World</h1>"

result = re.search(r"<.*?>", text)

# print(result.group() if result else None)

# Expected:
#
# <h1>
#
# WHY?
#
# .*? is LAZY.
#
# It takes as little as possible.
#
# Starting at "<", it keeps going only until it reaches
# the FIRST possible ">".
#
# Therefore:
#
# <h1>
#
# is returned.


# ------------------------------------------------------------
# EXAMPLE 3 - FIND ALL HTML-LIKE TAGS
# ------------------------------------------------------------

text = "<h1>Hello</h1><p>Welcome</p>"

tags = re.findall(r"<.*?>", text)

# print(tags)

# Expected:
#
# ['<h1>', '</h1>', '<p>', '</p>']
#
# The lazy .*? stops at each nearest ">".


# ------------------------------------------------------------
# EXAMPLE 4 - GREEDY + vs LAZY +?
# ------------------------------------------------------------

text = "start123end456end"

# Greedy +:
#
# \d+
#
# tries to match as many digits as possible.

result = re.search(r"\d+", text)

# print(result.group() if result else None)

# Expected:
# 123
#
# There are only three consecutive digits at this point.


# ------------------------------------------------------------
# Another useful example:
# ------------------------------------------------------------

text = "abc123xyz456"

result = re.search(r".+", text)

# print(result.group() if result else None)

# Expected:
# abc123xyz456
#
# .+ is greedy, so it takes as much as possible.


# ------------------------------------------------------------
# LAZY VERSION:
# ------------------------------------------------------------

text = "abc123xyz456"

result = re.search(r".+?", text)

# print(result.group() if result else None)

# Expected:
# a
#
# Why?
#
# .+? means:
# "Take as little as possible, but still satisfy +."
#
# The smallest possible match is one character.


# ============================================================
# GREEDY VS LAZY SUMMARY
# ============================================================
#
# Greedy:
#
# *     -> as much as possible
# +     -> as much as possible
# {2,5} -> as much as possible within the range
#
# Lazy:
#
# *?     -> as little as possible
# +?     -> as little as possible
# {2,5}? -> as little as possible within the range
#
# ------------------------------------------------------------
#
# Example:
#
# <.*>
#
# -> greedy
# -> likely takes from first < to last >
#
# ------------------------------------------------------------
#
# <.*?>
#
# -> lazy
# -> takes from first < to nearest >
#
# ============================================================



# ============================================================
# 3. NON-CAPTURING GROUPS
# ============================================================
#
# We already learned about groups:
#
# ( ... )
#
# Parentheses create a CAPTURING GROUP.
#
# Example:
#
# (cat|dog)
#
# The matched "cat" or "dog" can be captured and accessed.
#
# ------------------------------------------------------------
#
# Sometimes, however, we need parentheses ONLY for grouping.
#
# We don't need to capture the result.
#
# That's when we use:
#
# (?:...)
#
# This is called a:
#
# NON-CAPTURING GROUP.
#
# ------------------------------------------------------------
#
# Simple way to remember:
#
# (...)
# -> Group AND capture.
#
# (?:...)
# -> Group, but DON'T capture.
#
# ============================================================


# ------------------------------------------------------------
# EXAMPLE 1 - NORMAL CAPTURING GROUP
# ------------------------------------------------------------

text = "cat dog"

result = re.search(r"(cat|dog)", text)

# print(result.group(0) if result else None)
# print(result.group(1) if result else None)

# Expected:
#
# cat
# cat
#
# group(0)
# -> entire match
#
# group(1)
# -> first captured group


# ------------------------------------------------------------
# EXAMPLE 2 - NON-CAPTURING GROUP
# ------------------------------------------------------------

text = "cat dog"

result = re.search(r"(?:cat|dog)", text)

# print(result.group(0) if result else None)

# Expected:
# cat
#
# But there is NO group(1).
#
# Why?
#
# (?:cat|dog)
#
# is a non-capturing group.


# ------------------------------------------------------------
# EXAMPLE 3 - GROUPING WITHOUT NEEDING CAPTURE
# ------------------------------------------------------------
#
# Suppose we want:
#
# "cat" or "dog"
#
# followed by "s".
#
# ------------------------------------------------------------

text = "cats dogs"

matches = re.findall(r"(?:cat|dog)s", text)

# print(matches)

# Expected:
#
# ['cats', 'dogs']
#
# We only care about the complete match.
#
# We don't need Regex to separately capture "cat" or "dog".
#
# So:
#
# (?:cat|dog)
#
# is appropriate.


# ------------------------------------------------------------
# EXAMPLE 4 - CAPTURING CAN CHANGE findall() OUTPUT
# ------------------------------------------------------------
#
# This is VERY important.
#
# With a capturing group:
#
# ------------------------------------------------------------

text = "I have cat and dog."

matches = re.findall(r"(cat|dog)", text)

# print(matches)

# Expected:
#
# ['cat', 'dog']
#
# Because findall() returns the captured group.


# ------------------------------------------------------------
# Now use a non-capturing group:
# ------------------------------------------------------------

matches = re.findall(r"(?:cat|dog)", text)

# print(matches)

# Expected:
#
# ['cat', 'dog']
#
# In this simple case the result looks the same.
#
# But the difference becomes more obvious when there are
# other groups in the pattern.


# ------------------------------------------------------------
# EXAMPLE 5 - CAPTURE ONE PART, DON'T CAPTURE ANOTHER
# ------------------------------------------------------------

text = "John: 25, Alice: 30"

# We want:
#
# Capture the name.
#
# But we don't need to capture the ":".
#
# Pattern:
#
# (\w+)       -> capture the name
# (?:\:)      -> group ":" without capturing
# \s          -> space
# (\d+)       -> capture the age
#
# ------------------------------------------------------------

matches = re.findall(r"(\w+)(?::)\s(\d+)", text)

# print(matches)

# Expected:
#
# [('John', '25'), ('Alice', '30')]
#
# NOTE:
#
# (?::)
#
# is technically a non-capturing group containing ":".
#
# You could simply write ":" here because grouping isn't
# necessary, but this example demonstrates the concept.


# ============================================================
# WHEN SHOULD YOU USE (?:...)?
# ============================================================
#
# Use a non-capturing group when:
#
# 1. You need parentheses for grouping.
#
# 2. You DON'T need the group's value later.
#
# Example:
#
# (?:cat|dog)
#
# ------------------------------------------------------------
#
# This is especially useful in larger Regex patterns where
# you only want to capture the information you actually need.
#
# ============================================================



# ============================================================
# 4. LOOKAHEADS AND LOOKBEHINDS
# ============================================================
#
# This is the most advanced topic in this file.
#
# Don't worry if it feels strange at first.
#
# ------------------------------------------------------------
#
# Lookarounds allow Regex to CHECK something
# WITHOUT INCLUDING THAT SOMETHING IN THE MATCH.
#
# Think:
#
# "Look around and check, but don't consume it."
#
# There are four main types:
#
# Positive Lookahead:
# (?=...)
#
# Negative Lookahead:
# (?!...)
#
# Positive Lookbehind:
# (?<=...)
#
# Negative Lookbehind:
# (?<!...)
#
# ------------------------------------------------------------
#
# LOOKAHEAD:
#
# Look to the RIGHT.
#
# LOOKBEHIND:
#
# Look to the LEFT.
#
# ============================================================


# ============================================================
# 4.1 POSITIVE LOOKAHEAD (?=...)
# ============================================================
#
# (?=...)
#
# means:
#
# "The next characters MUST match this pattern."
#
# But the characters inside the lookahead are NOT included
# in the actual match.
#
# ------------------------------------------------------------
#
# Think:
#
# "Find X, but only if Y comes immediately after it."
#
# ============================================================


# ------------------------------------------------------------
# EXAMPLE 1
# Find "Python" only when it is followed by "3".
# ------------------------------------------------------------

text = "Python3 Python2 Python3"

matches = re.findall(r"Python(?=3)", text)

# print(matches)

# Expected:
#
# ['Python', 'Python']
#
# Why?
#
# First "Python3":
# Python -> matched
# (?=3)  -> checks that 3 comes next
# YES
#
# "Python" is returned.
#
# For "Python2":
# (?=3) fails.
#
# Notice:
#
# The "3" is NOT included in the match.


# ------------------------------------------------------------
# EXAMPLE 2
# Find numbers followed by "kg".
# ------------------------------------------------------------

text = "10kg 20kg 30lb"

matches = re.findall(r"\d+(?=kg)", text)

# print(matches)

# Expected:
#
# ['10', '20']
#
# Why not 30?
#
# Because:
#
# 30lb
#
# is NOT followed by kg.
#
# The result contains:
#
# 10
# 20
#
# NOT:
#
# 10kg
# 20kg
#
# because the lookahead only CHECKS "kg".


# ------------------------------------------------------------
# EXAMPLE 3
# Find a word followed by "!"
# ------------------------------------------------------------

text = "hello3! world hello! Python"

matches = re.findall(r"\w+(?=!)", text)

# print(matches)

# Expected:
#
# ['hello', 'hello']
#
# The ! is checked but not included in the result.


# ============================================================
# 4.2 NEGATIVE LOOKAHEAD (?!...)
# ============================================================
#
# (?!...)
#
# means:
#
# "The next characters MUST NOT match this pattern."
#
# ------------------------------------------------------------
#
# Think:
#
# "Find X, but NOT if Y comes immediately after it."
#
# ============================================================


# ------------------------------------------------------------
# EXAMPLE 1
# Find numbers that are NOT followed by "kg".
# ------------------------------------------------------------

text = "10kg 20kg 30lb 40"

matches = re.findall(r"\d+(?!kg)", text)

# print(matches)

# IMPORTANT:
#
# This pattern demonstrates a tricky Regex behavior.
#
# Because \d+ is greedy and (?!kg) checks only at the
# current position, this may not behave the way a beginner
# expects in every context.
#
# A safer approach is often to include the boundary/context
# more carefully.
#
# For learning purposes, remember:
#
# (?!kg)
#
# means:
#
# "At this exact position, kg must NOT be next."


# ------------------------------------------------------------
# EXAMPLE 2
# Find "Python" that is NOT followed by "3".
# ------------------------------------------------------------

text = "Python3 Python2 Python"

matches = re.findall(r"Python(?!3)", text)

# print(matches)

# Expected:
#
# ['Python', 'Python']
#
# The first Python is followed by 3 -> rejected.
#
# The second Python is followed by 2 -> accepted.
#
# The third Python is followed by nothing -> accepted.


# ------------------------------------------------------------
# EXAMPLE 3
# Find "cat" NOT followed by "s".
# ------------------------------------------------------------

text = "cat cats cat dog"

matches = re.findall(r"cat(?!s)", text)

# print(matches)

# Expected:
#
# ['cat', 'cat']
#
# The "cat" inside "cats" is rejected.
#
# The complete "cat" words are accepted.


# ============================================================
# 4.3 POSITIVE LOOKBEHIND (?<=...)
# ============================================================
#
# Positive lookbehind checks what comes BEFORE the match.
#
# (?<=...)
#
# means:
#
# "The characters immediately BEFORE this position
# MUST match this pattern."
#
# ------------------------------------------------------------
#
# Lookahead:
#
# X(?=Y)
#
# Check what comes AFTER X.
#
# ------------------------------------------------------------
#
# Lookbehind:
#
# (?<=Y)X
#
# Check what comes BEFORE X.
#
# ============================================================


# ------------------------------------------------------------
# EXAMPLE 1
# Find numbers that come after "$".
# ------------------------------------------------------------

text = "$100 $200 $300"

matches = re.findall(r"(?<=\$)\d+", text)

# print(matches)

# Expected:
#
# ['100', '200', '300']
#
# (?<=\$)
# checks that "$" is immediately before the number.
#
# But "$" is NOT included in the result.


# ------------------------------------------------------------
# EXAMPLE 2
# Find a username after "User:".
# ------------------------------------------------------------

text = "User: John User: Alice User: Bob"

matches = re.findall(r"(?<=User: )\w+", text)

# print(matches)

# Expected:
#
# ['John', 'Alice', 'Bob']
#
# The pattern checks:
#
# "User: "
#
# before the username.
#
# But only the username is returned.


# ------------------------------------------------------------
# EXAMPLE 3
# Find words after "#".
# ------------------------------------------------------------

text = "#python #regex #coding"

matches = re.findall(r"(?<=#)\w+", text)

# print(matches)

# Expected:
#
# ['python', 'regex', 'coding']
#
# "#" is checked but not included in the match.


# ============================================================
# 4.4 NEGATIVE LOOKBEHIND (?<!...)
# ============================================================
#
# Negative lookbehind means:
#
# "The characters BEFORE this position must NOT match
# this pattern."
#
# ------------------------------------------------------------
#
# Think:
#
# "Find X, but only if Y is NOT immediately before it."
#
# ============================================================


# ------------------------------------------------------------
# EXAMPLE 1
# Find numbers NOT preceded by "$".
# ------------------------------------------------------------

text = "$100 200 $300 400"

matches = re.findall(r"(?<!\$)\b\d+\b", text)

# print(matches)

# Expected:
#
# ['200', '400']
#
# 100 -> preceded by $
# -> rejected
#
# 200 -> not preceded by $
# -> accepted
#
# 300 -> preceded by $
# -> rejected
#
# 400 -> not preceded by $
# -> accepted


# ------------------------------------------------------------
# EXAMPLE 2
# Find "cat" NOT preceded by "s".
# ------------------------------------------------------------

text = "cat scat cat"

matches = re.findall(r"(?<!s)cat", text)

# print(matches)

# Expected:
#
# ['cat', 'cat']
#
# The "cat" in "scat" is rejected because "s" comes
# immediately before it.


# ------------------------------------------------------------
# EXAMPLE 3
# Find "Python" NOT preceded by "#".
# ------------------------------------------------------------

text = "Python #Python Python"

matches = re.findall(r"(?<!#)Python", text)

# print(matches)

# Expected:
#
# ['Python', 'Python']
#
# The #Python occurrence is rejected.
#
# The other Python occurrences are accepted.


# ============================================================
# 5. LOOKAHEAD VS LOOKBEHIND
# ============================================================
#
# This is the easiest way to remember them:
#
# ------------------------------------------------------------
#
# LOOKAHEAD:
#
# (?=...)
# (?!...)
#
# Looks to the RIGHT.
#
# ------------------------------------------------------------
#
# LOOKBEHIND:
#
# (?<=...)
# (?<!...)
#
# Looks to the LEFT.
#
# ============================================================


# Example:
#
# "Find 100 only if $ is BEFORE it."
#
# Use LOOKBEHIND:
#
# (?<=\$)100
#
#
# "Find 100 only if kg is AFTER it."
#
# Use LOOKAHEAD:
#
# 100(?=kg)
#
# ============================================================


# ============================================================
# 6. PRACTICAL EXAMPLE - PASSWORD WITH LOOKAHEADS
# ============================================================
#
# Lookaheads are very useful for checking multiple password
# requirements.
#
# Suppose we want:
#
# - At least 8 characters
# - At least one uppercase letter
# - At least one lowercase letter
# - At least one digit
#
# ------------------------------------------------------------
#
# Instead of checking each condition separately, we can
# create one Regex using lookaheads.
#
# ------------------------------------------------------------
#
# Pattern:
#
# ^(?=.*[A-Z])(?=.*[a-z])(?=.*\d).{8,}$
#
# Let's break it down.
#
# ------------------------------------------------------------
#
# ^
# -> beginning of string
#
# ------------------------------------------------------------
#
# (?=.*[A-Z])
# -> somewhere ahead, there must be an uppercase letter
#
# ------------------------------------------------------------
#
# (?=.*[a-z])
# -> somewhere ahead, there must be a lowercase letter
#
# ------------------------------------------------------------
#
# (?=.*\d)
# -> somewhere ahead, there must be a digit
#
# ------------------------------------------------------------
#
# .{8,}
# -> at least 8 characters
#
# ------------------------------------------------------------
#
# $
# -> end of string
#
# ============================================================


# Example 1:

password = "Hello123"

result = re.search(
    r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d).{8,}$",
    password
)

# print(bool(result))

# Expected:
# True


# Example 2:

password = "hello123"

result = re.search(
    r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d).{8,}$",
    password
)

# print(bool(result))

# Expected:
# False
#
# No uppercase letter.


# Example 3:

password = "HELLO123"

result = re.search(
    r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d).{8,}$",
    password
)

# print(bool(result))

# Expected:
# False
#
# No lowercase letter.


# Example 4:

password = "HelloWorld"

result = re.search(
    r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d).{8,}$",
    password
)

# print(bool(result))

# Expected:
# False
#
# No digit.


# ============================================================
# 7. PRACTICAL EXAMPLE - PRICE EXTRACTION
# ============================================================
#
# Suppose we have:
#
# $100
# $250
# $500
#
# We want ONLY the numbers, not the "$".
#
# ------------------------------------------------------------


text = "Products cost $100, $250 and $500."

prices = re.findall(r"(?<=\$)\d+", text)

# print(prices)

# Expected:
#
# ['100', '250', '500']
#
# This is a perfect use case for lookbehind:
#
# (?<=\$)
#
# checks for "$" before the number,
# but does not include "$" in the result.


# ============================================================
# 8. PRACTICAL EXAMPLE - HASHTAGS
# ============================================================
#
# We have:
#
# #python
# #regex
# #coding
#
# We want only:
#
# python
# regex
# coding
#
# ------------------------------------------------------------


text = "I love #python and #regex. #coding is fun."

hashtags = re.findall(r"(?<=#)\w+", text)

# print(hashtags)

# Expected:
#
# ['python', 'regex', 'coding']
#
# Lookbehind checks for "#"
# but does not include "#" in the result.


# ============================================================
# 9. PRACTICAL EXAMPLE - HTML-LIKE CONTENT
# ============================================================
#
# Let's combine:
#
# greedy/lazy matching
# non-capturing groups
#
# ------------------------------------------------------------


text = """
<h1>Hello World</h1>
<p>This is a paragraph.</p>
<p>Another paragraph.</p>
"""


# ------------------------------------------------------------
# GREEDY:
# ------------------------------------------------------------

result = re.search(r"<.*>", text, re.S)

# print(result.group() if result else None)

# This can consume a very large portion of the text because
# .* is greedy.


# ------------------------------------------------------------
# LAZY:
# ------------------------------------------------------------

result = re.search(r"<.*?>", text, re.S)

# print(result.group() if result else None)

# Expected:
#
# <h1>
#
# Because .*? is lazy and stops at the first possible >.


# ------------------------------------------------------------
# FIND ALL TAGS:
# ------------------------------------------------------------

tags = re.findall(r"<.*?>", text, re.S)

# print(tags)

# Expected:
#
# ['<h1>',
#  '</h1>',
#  '<p>',
#  '</p>',
#  '<p>',
#  '</p>']


# ============================================================
# 10. COMPLETE SUMMARY
# ============================================================
#
# ============================================================
# 1. PRE-COMPILING
# ============================================================
#
# Instead of:
#
# re.search(r"\d+", text)
#
# repeatedly:
#
# pattern = re.compile(r"\d+")
#
# Then:
#
# pattern.search(text)
# pattern.findall(text)
#
# Use it when you reuse the same Regex pattern.
#
#
# ============================================================
# 2. GREEDY VS LAZY
# ============================================================
#
# GREEDY:
#
# *
# +
# {2,5}
#
# Tries to match as MUCH as possible.
#
# ------------------------------------------------------------
#
# LAZY:
#
# *?
# +?
# {2,5}?
#
# Tries to match as LITTLE as possible.
#
# ------------------------------------------------------------
#
# Example:
#
# <.*>
# -> greedy
#
# <.*?>
# -> lazy
#
#
# ============================================================
# 3. NON-CAPTURING GROUP
# ============================================================
#
# Normal group:
#
# (...)
#
# -> groups AND captures.
#
# ------------------------------------------------------------
#
# Non-capturing group:
#
# (?:...)
#
# -> groups but DOES NOT capture.
#
# ------------------------------------------------------------
#
# Use:
#
# (?:cat|dog)
#
# when you need grouping but don't need the value separately.
#
#
# ============================================================
# 4. LOOKAHEADS / LOOKBEHINDS
# ============================================================
#
# Lookarounds CHECK surrounding text without including it
# in the match.
#
# ------------------------------------------------------------
#
# POSITIVE LOOKAHEAD:
#
# (?=...)
#
# "Something MUST come after."
#
#
# NEGATIVE LOOKAHEAD:
#
# (?!...)
#
# "Something MUST NOT come after."
#
#
# POSITIVE LOOKBEHIND:
#
# (?<=...)
#
# "Something MUST come before."
#
#
# NEGATIVE LOOKBEHIND:
#
# (?<!...)
#
# "Something MUST NOT come before."
#
# ============================================================


# ============================================================
# FINAL MEMORY TRICK
# ============================================================
#
# Think of Regex like this:
#
#
# PRE-COMPILE
# ------------
# "Prepare my pattern so I can reuse it."
#
# re.compile(...)
#
#
# GREEDY
# -------
# "Give me MORE."
#
# .*
#
#
# LAZY
# ----
# "Give me LESS."
#
# .*?
#
#
# CAPTURING GROUP
# ---------------
# "Group this AND remember it."
#
# (...)
#
#
# NON-CAPTURING GROUP
# -------------------
# "Group this, but don't remember it separately."
#
# (?:...)
#
#
# LOOKAHEAD
# ---------
# "Look RIGHT and check."
#
# (?=...)
# (?!...)
#
#
# LOOKBEHIND
# ----------
# "Look LEFT and check."
#
# (?<=...)
# (?<!...)
#
#
# ============================================================
#
# If you remember only these four ideas for now:
#
# re.compile() -> reuse a Regex
#
# *?           -> lazy matching
#
# (?:...)      -> group without capturing
#
# (?=...)      -> look ahead
# (?<=...)     -> look behind
#
# you're already in a very good position to start writing
# more advanced Regex patterns.
#
# ============================================================