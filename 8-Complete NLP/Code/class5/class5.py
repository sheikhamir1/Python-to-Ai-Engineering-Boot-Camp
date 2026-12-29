# ============================================================
# PYTHON REGEX - FLAGS & SPECIAL SEQUENCES
# ============================================================
#
# This file covers:
#
# 1. Regex FLAGS
# 2. Regex SPECIAL SEQUENCES
#
# ------------------------------------------------------------
# FLAGS:
#
# Flags change HOW Regex behaves.
#
# Example:
#
# re.IGNORECASE
#
# tells Regex:
# "Don't care about uppercase/lowercase."
#
# ------------------------------------------------------------
#
# SPECIAL SEQUENCES:
#
# Special sequences usually start with a backslash (\).
#
# Examples:
#
# \d  -> digit
# \D  -> NOT a digit
# \s  -> whitespace
# \S  -> NOT whitespace
# \w  -> word character
# \W  -> NOT a word character
# \b  -> word boundary
# \B  -> NOT a word boundary
# \A  -> beginning of string
# \Z  -> end of string
#
# ============================================================


import re


# ============================================================
# PART 1 - REGEX FLAGS
# ============================================================


# ============================================================
# 1. re.IGNORECASE / re.I
# ============================================================
#
# re.IGNORECASE tells Regex to ignore uppercase/lowercase.
#
# Normally:
#
# "python" != "Python"
#
# With re.IGNORECASE:
#
# "python" == "Python" == "PYTHON"
#
# ------------------------------------------------------------


# Example 1:

text = "Python is easy."

result = re.search(r"python", text, re.IGNORECASE)

# print(result.group() if result else None)

# Expected:
# Python
#
# Even though our pattern says "python",
# it matches "Python" because of re.IGNORECASE.


# Example 2:

text = "HELLO WORLD"

result = re.search(r"hello", text, re.I)

# print(result.group() if result else None)

# Expected:
# HELLO


# Example 3:

text = "I LOVE PYTHON"

result = re.findall(r"python", text, re.IGNORECASE)

# print(result)

# Expected:
# ['PYTHON']


# re.I is simply the shorter version of:
#
# re.IGNORECASE


# ============================================================
# 2. re.MULTILINE / re.M
# ============================================================
#
# re.MULTILINE changes how ^ and $ work.
#
# Normally:
#
# ^ -> beginning of the ENTIRE string
# $ -> end of the ENTIRE string
#
# With re.MULTILINE:
#
# ^ -> beginning of EACH LINE
# $ -> end of EACH LINE
#
# This is especially useful when your string contains
# multiple lines.
#
# ------------------------------------------------------------


# Example 1:

text = """Python
Java
Python
C++"""

# ^Python normally checks only the beginning of the
# entire string.
#
# With re.MULTILINE, ^Python checks every line.

matches = re.findall(r"^Python", text, re.MULTILINE)

# print(matches)

# Expected:
# ['Python', 'Python']


# Example 2:

text = """apple
banana
apple
orange"""

# Find "apple" when it appears at the beginning of a line.

matches = re.findall(r"^apple", text, re.M)

# print(matches)

# Expected:
# ['apple', 'apple']


# Example 3:

text = """hello
world
hello"""

# $ checks the END of each line when re.M is used.

matches = re.findall(r"hello$", text, re.MULTILINE)

# print(matches)

# Expected:
# ['hello', 'hello']


# IMPORTANT:
#
# re.M is useful when working with multiline text.
#
# Without re.M:
#
# ^ and $ refer to the whole string.
#
# With re.M:
#
# ^ and $ can refer to each individual line.


# ============================================================
# 3. re.DOTALL / re.S
# ============================================================
#
# Normally "." means:
#
# "Any character EXCEPT a newline."
#
# re.DOTALL changes this.
#
# With re.DOTALL:
#
# "." can also match newline characters.
#
# ------------------------------------------------------------


# Example 1:

text = """Hello
World"""

# Without re.S, "." does not normally cross the newline.

result = re.search(r"Hello.World", text, re.DOTALL)

# print(result.group() if result else None)

# Expected:
#
# Hello
# World


# Example 2:

text = """Python
is
easy"""

# "." can match the newline characters because of re.S.

result = re.search(r"Python.*easy", text, re.S)

# print(result.group() if result else None)

# Expected:
#
# Python
# is
# easy


# Example 3:

text = """Start
Middle
End"""

result = re.search(r"Start.*End", text, re.DOTALL)

# print(result.group() if result else None)

# Expected:
#
# Start
# Middle
# End


# IMPORTANT:
#
# re.S is useful when you want "." to work across multiple
# lines.


# ============================================================
# 4. re.ASCII / re.A
# ============================================================
#
# re.ASCII makes certain Regex sequences such as:
#
# \w
# \W
# \b
# \B
# \d
# \D
# \s
# \S
#
# behave using ASCII definitions.
#
# This matters mostly when working with Unicode/non-ASCII
# characters.
#
# In normal Python 3 Regex, Unicode matching is already
# the default.
#
# ------------------------------------------------------------


# Example 1:

text = "hello123"

matches = re.findall(r"\w+", text, re.ASCII)

# print(matches)

# Expected:
# ['hello123']


# Example 2:

text = "ABC_123"

matches = re.findall(r"\w+", text, re.A)

# print(matches)

# Expected:
# ['ABC_123']


# Example 3:

text = "hello world"

matches = re.findall(r"\w+", text, re.ASCII)

# print(matches)

# Expected:
# ['hello', 'world']


# IMPORTANT:
#
# For beginners, you don't need to use re.ASCII very often.
#
# It becomes more useful when you specifically need
# ASCII-only Regex behavior.


# ============================================================
# 5. re.VERBOSE / re.X
# ============================================================
#
# re.VERBOSE makes complicated Regex easier to read.
#
# It allows you to:
#
# - Add spaces inside the pattern
# - Add comments inside the pattern
#
# This is extremely useful for long Regex patterns.
#
# ------------------------------------------------------------


# Example 1:

pattern = r"""
    \d{3}      # exactly 3 digits
    -          # a hyphen
    \d{3}      # exactly 3 digits
"""

text = "123-456"

result = re.search(pattern, text,  re.VERBOSE)

# print(result.group() if result else None)

# Expected:
# 123-456


# Example 2:

pattern = r"""
    \d{2}      # day
    -
    \d{2}      # month
    -
    \d{4}      # year
"""

text = "18-08-2026"

result = re.search(pattern, text, re.X)

# print(result.group() if result else None)

# Expected:
# 18-08-2026


# Example 3:

pattern = r"""
    \w+        # username
    @          # @ symbol
    \w+        # website name
    \.         # actual dot
    \w+        # domain extension
"""

text = "john@gmail.com"

result = re.search(pattern, text, re.VERBOSE)

# print(result.group() if result else None)

# Expected:
# john@gmail.com


# IMPORTANT:
#
# re.VERBOSE doesn't change WHAT you are searching for.
#
# It makes the Regex easier for humans to read and maintain.


# ============================================================
# 6. re.DEBUG
# ============================================================
#
# re.DEBUG is mainly a learning/debugging tool.
#
# It tells Python to display information about how Python
# internally understands the Regex pattern.
#
# Unlike the other flags, this flag is normally used when
# you are debugging a Regex.
#
# ------------------------------------------------------------


# Example 1:

pattern = r"\d+"

# Uncomment this to see Regex debugging information.
#
# re.search(pattern, "123", re.DEBUG)


# Example 2:

pattern = r"hello"

# re.search(pattern, "hello", re.DEBUG)


# Example 3:

pattern = r"\w+@\w+\.\w+"

# re.search(pattern, "test@gmail.com", re.DEBUG)


# IMPORTANT:
#
# re.DEBUG can produce a lot of technical output.
#
# You usually DON'T need it when writing normal Regex.
#
# It is mainly useful when trying to understand or debug
# a complicated Regex pattern.


# ============================================================
# 7. re.NOFLAG
# ============================================================
#
# re.NOFLAG means:
#
# "No Regex flags are being used."
#
# It is useful when writing functions where the caller may
# optionally provide a flag.
#
# ------------------------------------------------------------


# Example 1:

text = "Python"

result = re.search(r"Python", text, re.NOFLAG)

# print(result.group() if result else None)

# Expected:
# Python


# Example 2:

text = "hello"

result = re.search(r"hello", text, re.NOFLAG)

# print(result.group() if result else None)

# Expected:
# hello


# Example 3:

text = "12345"

result = re.search(r"\d+", text, re.NOFLAG)

# print(result.group() if result else None)

# Expected:
# 12345


# Think of re.NOFLAG as:
#
# "I am not changing the normal Regex behavior."


# ============================================================
# 8. re.UNICODE / re.U
# ============================================================
#
# Python 3 Regex uses Unicode behavior by default.
#
# Therefore, you normally DON'T need to explicitly use
# re.UNICODE.
#
# ------------------------------------------------------------


# Example 1:

text = "café"

matches = re.findall(r"\w+", text, re.UNICODE)

# print(matches)

# Expected:
# ['café']


# Example 2:

text = "Python café"

matches = re.findall(r"\w+", text, re.U)

# print(matches)

# Expected:
# ['Python', 'café']


# Example 3:

text = "hello_world123"

matches = re.findall(r"\w+", text, re.UNICODE)

# print(matches)

# Expected:
# ['hello_world123']


# IMPORTANT:
#
# In Python 3, Unicode Regex behavior is already the default.
#
# So re.UNICODE is usually unnecessary.


# ============================================================
# PART 2 - SPECIAL SEQUENCES
# ============================================================


# ============================================================
# 9. \A - BEGINNING OF THE STRING
# ============================================================
#
# \A checks whether the pattern is at the VERY beginning
# of the entire string.
#
# It is similar to ^ when you are NOT using multiline
# behavior.
#
# ------------------------------------------------------------


# Example 1:

text = "The rain is coming"

result = re.search(r"\AThe", text)

# print(result.group() if result else None)

# Expected:
# The


# Example 2:

text = "Hello World"

result = re.search(r"\AHello", text)

# print(result.group() if result else None)

# Expected:
# Hello


# Example 3:

text = "Python is fun"

result = re.search(r"\APython", text)

# print(result.group() if result else None)

# Expected:
# Python


# Remember:
#
# \A = absolute beginning of the string.


# ============================================================
# 10. \b - WORD BOUNDARY
# ============================================================
#
# \b means WORD BOUNDARY.
#
# It checks the boundary between:
#
# a word character (\w)
# and
# a non-word character (\W)
#
# It is extremely useful when you want to find a complete word.
#
# ------------------------------------------------------------


# Example 1:

text = "I have a cat."

# \bcat\b means:
#
# "cat" must be a complete word.
#
# The spaces/punctuation around "cat" create boundaries.

result = re.search(r"\bcat\b", text)

# print(result.group() if result else None)

# Expected:
# cat


# Example 2:

text = "I like cats."

# Searching for the COMPLETE word "cat".
#
# "cat" is inside "cats", so there is no word boundary
# after "cat".

result = re.search(r"\bcat\b", text)

# print(result)

# Expected:
# None


# Example 3:

text = "cat category scatter"

# Find "cat" only when it is a complete word.

matches = re.findall(r"\bcat\b", text)

# print(matches)

# Expected:
# ['cat']


# VERY IMPORTANT:
#
# \bcat\b
#
# means:
#
# "Find cat as a complete word."
#
# This is different from:
#
# cat
#
# which can also match:
#
# cats
# category
# scatter


# ============================================================
# 11. \B - NOT A WORD BOUNDARY
# ============================================================
#
# \B means:
#
# "There must NOT be a word boundary here."
#
# In simple terms:
#
# Find something when it is INSIDE a word rather than
# at the edge of a word.
#
# ------------------------------------------------------------


# Example 1:

text = "rain"

# In "rain", the "ain" starts after the "r".
#
# The position before "ain" is inside the word,
# so there is NO word boundary there.

result = re.search(r"\Bain", text)

# print(result.group() if result else None)

# Expected:
# ain


# Example 2:

text = "Spain"

result = re.search(r"\Bain", text)

# print(result.group() if result else None)

# Expected:
# ain


# Example 3:

text = "again"

result = re.search(r"ain\B", text)

# print(result.group() if result else None)

# Expected:
# ain
#
# Because "ain" is followed by "g", which is another
# word character, so there is no word boundary there.


# IMPORTANT:
#
# \b -> there IS a word boundary.
#
# \B -> there is NO word boundary.


# ============================================================
# 12. \d - DIGIT
# ============================================================
#
# \d matches digits.
#
# For the common ASCII case:
#
# 0 1 2 3 4 5 6 7 8 9
#
# ------------------------------------------------------------


# Example 1:

text = "Age: 25"

matches = re.findall(r"\d", text)

# print(matches)

# Expected:
# ['2', '5']


# Example 2:

text = "Price: $150"

matches = re.findall(r"\d+", text)

# print(matches)

# Expected:
# ['150']


# Example 3:

text = "There are 10 apples and 20 oranges."

matches = re.findall(r"\d+", text)

# print(matches)

# Expected:
# ['10', '20']


# Remember:
#
# \d  -> one digit
# \d+ -> one or more digits
# \d{4} -> exactly four digits


# ============================================================
# 13. \D - NOT A DIGIT
# ============================================================
#
# \D is the opposite of \d.
#
# \D means:
#
# "Match something that is NOT a digit."
#
# ------------------------------------------------------------


# Example 1:

text = "abc123"

matches = re.findall(r"\D+", text)

# print(matches)

# Expected:
# ['abc']


# Example 2:

text = "Hello World 123"

matches = re.findall(r"\D+", text)

# print(matches)

# Expected:
# ['Hello World ']


# Example 3:

text = "abc-123"

matches = re.findall(r"\D+", text)

# print(matches)

# Expected:
# ['abc-']


# Important:
#
# \d -> digit
# \D -> NOT a digit


# ============================================================
# 14. \s - WHITESPACE
# ============================================================
#
# \s matches whitespace characters.
#
# This includes things like:
#
# space
# tab
# newline
#
# ------------------------------------------------------------


# Example 1:

text = "Hello World"

matches = re.findall(r"\s", text)

# print(matches)

# Expected:
# [' ']


# Example 2:

text = "Python is very          easy"

matches = re.findall(r"\s+", text)

# print(matches)

# Expected:
# [' ', ' ', ' ']


# Example 3:

text = "Hello\nWorld"

matches = re.findall(r"\s", text)

# print(matches)

# Expected:
# ['\n']


# ============================================================
# 15. \S - NOT WHITESPACE
# ============================================================
#
# \S is the opposite of \s.
#
# It matches characters that are NOT whitespace.
#
# ------------------------------------------------------------


# Example 1:

text = "Hello World"

matches = re.findall(r"\S+", text)

# print(matches)

# Expected:
# ['Hello', 'World']


# Example 2:

text = "Python is easy"

matches = re.findall(r"\S+", text)

# print(matches)

# Expected:
# ['Python', 'is', 'easy']


# Example 3:

text = "Hello123 World456"

matches = re.findall(r"\S+", text)

# print(matches)

# Expected:
# ['Hello123', 'World456']


# Remember:
#
# \s  -> whitespace
# \S  -> NOT whitespace


# ============================================================
# 16. \w - WORD CHARACTER
# ============================================================
#
# \w generally matches:
#
# letters
# digits
# underscore
#
# Examples:
#
# A-Z
# a-z
# 0-9
# _
#
# ------------------------------------------------------------


# Example 1:

text = "Python_123"

matches = re.findall(r"\w+", text)

# print(matches)

# Expected:
# ['Python_123']


# Example 2:

text = "hello world"

matches = re.findall(r"\w+", text)

# print(matches)

# Expected:
# ['hello', 'world']


# Example 3:

text = "user_123"

matches = re.findall(r"\w+", text)

# print(matches)

# Expected:
# ['user_123']


# Remember:
#
# \w+ is very commonly used to find words/word-like strings.


# ============================================================
# 17. \W - NOT A WORD CHARACTER
# ============================================================
#
# \W is the opposite of \w.
#
# It matches characters that are NOT word characters.
#
# Examples:
#
# spaces
# punctuation
# symbols
#
# ------------------------------------------------------------


# Example 1:

text = "hello world"

matches = re.findall(r"\W+", text)

# print(matches)

# Expected:
# [' ']


# Example 2:

text = "hello,world!"

matches = re.findall(r"\W+", text)

# print(matches)

# Expected:
# [',', '!']
#
# Depending on adjacent non-word characters, they may appear
# grouped together.


# Example 3:

text = "Python@123.com"

matches = re.findall(r"\W+", text)

# print(matches)

# Expected:
# ['@', '.']


# Remember:
#
# \w -> word characters
# \W -> NOT word characters


# ============================================================
# 18. \Z - END OF THE STRING
# ============================================================
#
# \Z checks whether the pattern is at the END of the
# entire string.
# 
# ------------------------------------------------------------


# Example 1:

text = "I love Spain"

result = re.search(r"Spain\Z", text)

# print(result.group() if result else None)

# Expected:
# Spain


# Example 2:

text = "Hello World"

result = re.search(r"World\Z", text)

# print(result.group() if result else None)

# Expected:
# World


# Example 3:

text = "Python is fun"

result = re.search(r"fun\Z", text)

# print(result.group() if result else None)

# Expected:
# fun


# Remember:
#
# \A -> beginning of entire string
# \Z -> end of entire string


# ============================================================
# 19. \A vs ^ AND \Z vs $
# ============================================================
#
# These can look very similar.
#
# \A -> beginning of the entire string
# ^  -> beginning of string/line depending on re.MULTILINE
#
# \Z -> end of the entire string
# $  -> end of string/line depending on re.MULTILINE
#
# ------------------------------------------------------------


text = """Python
Java
Python"""

# With re.MULTILINE, ^ can match the beginning of EACH line.

matches = re.findall(r"^Python", text, re.MULTILINE)

# print(matches)

# Expected:
# ['Python', 'Python']


# But \A only checks the beginning of the entire string.

matches = re.findall(r"\APython", text, re.MULTILINE)

# print(matches)

# Expected:
# ['Python']


# ============================================================
# 20. BIG PRACTICAL EXAMPLE
# ============================================================
#
# Let's combine several special sequences.
#
# We have a list of email-like strings and want to find
# valid-looking emails.
#
# ------------------------------------------------------------


text = """
john@gmail.com
alice@yahoo.com
invalid-email
bob123@company.org
"""

# \w+       -> username
# @         -> @ symbol
# \w+       -> domain
# \.        -> actual dot
# \w+       -> extension
#
# This is a SIMPLE email pattern.
# Real-world email validation can be much more complicated.

emails = re.findall(r"\w+@\w+\.\w+", text)

# print(emails)

# Expected:
# ['john@gmail.com', 'alice@yahoo.com', 'bob123@company.org']


# ============================================================
# 21. FLAGS QUICK CHEAT SHEET
# ============================================================
#
# re.IGNORECASE / re.I
# -> Ignore uppercase/lowercase differences.
#
# re.MULTILINE / re.M
# -> ^ and $ work with each line.
#
# re.DOTALL / re.S
# -> . also matches newline.
#
# re.ASCII / re.A
# -> Use ASCII behavior for relevant special sequences.
#
# re.VERBOSE / re.X
# -> Allows readable Regex with spaces/comments.
#
# re.DEBUG
# -> Shows Regex debugging information.
#
# re.NOFLAG
# -> No flags.
#
# re.UNICODE / re.U
# -> Unicode behavior.
# -> Already the normal behavior in Python 3.
#
# ============================================================


# ============================================================
# 22. SPECIAL SEQUENCES QUICK CHEAT SHEET
# ============================================================
#
# \A
# -> Beginning of the entire string.
#
# \b
# -> Word boundary.
#
# \B
# -> NOT a word boundary.
#
# \d
# -> Digit.
#
# \D
# -> NOT a digit.
#
# \s
# -> Whitespace.
#
# \S
# -> NOT whitespace.
#
# \w
# -> Word character.
#
# \W
# -> NOT a word character.
#
# \Z
# -> End of the entire string.
#
# ============================================================


# ============================================================
# 23. MOST IMPORTANT ONES TO MEMORIZE FIRST
# ============================================================
#
# If you're learning Regex for the first time, focus on
# these before trying to memorize everything:
#
# \d   -> digit
#
# \w   -> word character
#
# \s   -> whitespace
#
# \D   -> NOT digit
#
# \W   -> NOT word character
#
# \S   -> NOT whitespace
#
# \b   -> word boundary
#
# ^    -> starts with
#
# $    -> ends with
#
# +    -> one or more
#
# *    -> zero or more
#
# ?    -> zero or one
#
# ============================================================


# ============================================================
# FINAL EXAMPLE - PUTTING EVERYTHING TOGETHER
# ============================================================
#
# Suppose we want to check a simple username:
#
# Requirements:
#
# - Starts with a letter
# - Contains letters, numbers, or underscore
# - Has at least 3 characters
# - Ends with a letter or number
#
# ------------------------------------------------------------


username = "john_123"

# Explanation:
#
# ^          -> Start of the string
#
# [a-zA-Z]  -> First character must be a letter
#
# \w{1,}    -> One or more word characters
#
# $          -> End of the string
#
# This is a simplified example.

result = re.search(r"^[a-zA-Z]\w+$", username)

# print(result.group() if result else None)

# Expected:
# john_123


# ============================================================
# FINAL IDEA
# ============================================================
#
# FLAGS change HOW Regex behaves.
#
# SPECIAL SEQUENCES give Regex shortcuts for common patterns.
#
# For example:
#
# re.I
# -> Ignore uppercase/lowercase.
#
# re.M
# -> Treat multiple lines separately for ^ and $.
#
# re.S
# -> Let "." match newlines.
#
# \d
# -> Digit.
#
# \w
# -> Word character.
#
# \s
# -> Whitespace.
#
# \b
# -> Word boundary.
#
# \A
# -> Beginning of entire string.
#
# \Z
# -> End of entire string.
#
# Once these become familiar, Regex becomes much easier
# because you can combine these small pieces into larger
# patterns.
#
# ===============================================================================