# ============================================================
# PYTHON REGEX - MINI PROJECTS
# ============================================================
#
# These projects combine the Regex concepts we already learned:
#
# \d       -> digit
# \w       -> word character
# \s       -> whitespace
# \b       -> word boundary
# [0-9]    -> digit range
# [a-z]    -> lowercase letters
# [A-Z]    -> uppercase letters
# [^...]   -> NOT
# +        -> one or more
# *        -> zero or more
# ?        -> zero or one
# {}       -> exact number / range
# ^        -> beginning
# $        -> ending
# ()       -> grouping
# |        -> OR
#
# Flags:
#
# re.I     -> ignore uppercase/lowercase
# re.M     -> multiline
# re.S     -> dot matches newline
#
# ============================================================


import re


# ============================================================
# MINI PROJECT 1
# PHONE NUMBER EXTRACTOR
# ============================================================
#
# GOAL:
#
# We have a piece of text containing phone numbers.
#
# We want to:
#
# 1. Find all 10-digit phone numbers.
# 2. Ignore numbers that aren't exactly 10 digits.
#
# ------------------------------------------------------------


text = """
Call John at 9876543210.
Call Alice at 9123456789.
The old number was 12345.
Another number is 9988776655.
"""

# Pattern:
#
# \b        -> word boundary
# [0-9]     -> a digit
# {10}      -> exactly 10 digits
# \b        -> word boundary
#
# So:
#
# \b[0-9]{10}\b
#
# means:
# "Find a complete sequence containing exactly 10 digits."

phone_numbers = re.findall(r"\b[0-9]{10}\b", text)

# print(phone_numbers)

# Expected:
#
# ['9876543210', '9123456789', '9988776655']
#
# Notice:
#
# 12345 is NOT returned because it has only 5 digits.


# ------------------------------------------------------------
# EXTRA:
# Let's check how many phone numbers we found.
# ------------------------------------------------------------

number_of_phones = len(phone_numbers)

# print(number_of_phones)

# Expected:
# 3


# ============================================================
# MINI PROJECT 2
# SIMPLE EMAIL EXTRACTOR
# ============================================================
#
# GOAL:
#
# Find email addresses from a piece of text.
#
# Example:
#
# john@gmail.com
# alice@yahoo.com
# bob123@company.org
#
# ------------------------------------------------------------
#
# We will create a SIMPLE email pattern.
#
# This is NOT a complete email validator.
# Real email rules are much more complicated.
#
# ------------------------------------------------------------


text = """
Contact John at john@gmail.com.
Alice's email is alice@yahoo.com.
You can also contact bob123@company.org.
This is not an email: hello@.
"""


# Pattern:
#
# \w+
# -> one or more word characters
#
# @
# -> actual @ character
#
# \w+
# -> one or more word characters
#
# \.
# -> actual dot
#
# \w+
# -> one or more word characters
#
# Complete pattern:
#
# \w+@\w+\.\w+
#
# ------------------------------------------------------------


emails = re.findall(r"\w+@\w+\.\w+", text)

# print(emails)

# Expected:
#
# ['john@gmail.com',
#  'alice@yahoo.com',
#  'bob123@company.org']
#
# hello@ is not included because it doesn't have:
#
# domain.extension


# ------------------------------------------------------------
# EXTRA:
# Find only emails from "gmail".
# ------------------------------------------------------------

gmail_emails = re.findall(r"\w+@gmail\.\w+", text)

# print(gmail_emails)

# Expected:
#
# ['john@gmail.com']


# ============================================================
# MINI PROJECT 3
# PASSWORD CHECKER
# ============================================================
#
# GOAL:
#
# We want to check whether a password follows some simple
# rules.
#
# Rules:
#
# 1. At least 8 characters.
# 2. Contains at least one uppercase letter.
# 3. Contains at least one lowercase letter.
# 4. Contains at least one digit.
#
# ------------------------------------------------------------
#
# We will NOT build one giant complicated Regex.
#
# Instead, we will check each rule separately.
#
# This is much easier for beginners to understand.
#
# ------------------------------------------------------------


password = "Hello123"


# ------------------------------------------------------------
# RULE 1:
# At least 8 characters
# ------------------------------------------------------------

if len(password) >= 8:
    length_ok = True
else:
    length_ok = False

# print(length_ok)

# Expected:
# True


# ------------------------------------------------------------
# RULE 2:
# Contains an uppercase letter
# ------------------------------------------------------------
#
# [A-Z]
# -> any uppercase letter
#
# ------------------------------------------------------------

uppercase = re.search(r"[A-Z]", password)

uppercase_ok = bool(uppercase)

# print(uppercase_ok)

# Expected:
# True


# ------------------------------------------------------------
# RULE 3:
# Contains a lowercase letter
# ------------------------------------------------------------
#
# [a-z]
# -> any lowercase letter
#
# ------------------------------------------------------------

lowercase = re.search(r"[a-z]", password)

lowercase_ok = bool(lowercase)

# print(lowercase_ok)

# Expected:
# True


# ------------------------------------------------------------
# RULE 4:
# Contains a digit
# ------------------------------------------------------------
#
# [0-9]
# -> any digit
#
# ------------------------------------------------------------

digit = re.search(r"[0-9]", password)

digit_ok = bool(digit)

# print(digit_ok)

# Expected:
# True


# ------------------------------------------------------------
# FINAL PASSWORD CHECK
# ------------------------------------------------------------

if length_ok and uppercase_ok and lowercase_ok and digit_ok:
    password_is_valid = True
else:
    password_is_valid = False

# print(password_is_valid)

# Expected:
# True
#
# Because:
#
# Hello123
# ^^^^^^^^
# 8 characters
#
# H -> uppercase
# ello -> lowercase
# 123 -> digits


# ------------------------------------------------------------
# TRY ANOTHER PASSWORD
# ------------------------------------------------------------

password = "Hello123"

length_ok = len(password) >= 8
uppercase_ok = bool(re.search(r"[A-Z]", password))
lowercase_ok = bool(re.search(r"[a-z]", password))
digit_ok = bool(re.search(r"[0-9]", password))

password_is_valid = (
    length_ok
    and uppercase_ok
    and lowercase_ok
    and digit_ok
)

# print(password_is_valid)

# Expected:
# False
#
# Why?
#
# hello123
# does NOT contain an uppercase letter.


# ============================================================
# MINI PROJECT 4
# TEXT ANALYZER
# ============================================================
#
# GOAL:
#
# We have a paragraph.
#
# We want to extract:
#
# 1. All numbers
# 2. All email addresses
# 3. All words
# 4. All uppercase words
#
# This combines several Regex concepts together.
#
# ------------------------------------------------------------


text = """
John bought 25 apples and 10 oranges.

For questions, email JOHN@gmail.com.

Alice bought 50 bananas.

Contact TEAM@example.com for more information.
"""


# ============================================================
# STEP 1 - FIND ALL NUMBERS
# ============================================================
#
# \d+
#
# means:
# one or more digits.
#
# ------------------------------------------------------------


numbers = re.findall(r"\d+", text)

# print(numbers)

# Expected:
#
# ['25', '10', '50']


# ============================================================
# STEP 2 - FIND EMAIL ADDRESSES
# ============================================================
#
# Simple email pattern:
#
# \w+@\w+\.\w+
#
# ------------------------------------------------------------


emails = re.findall(r"\w+@\w+\.\w+", text)

# print(emails)

# Expected:
#
# ['JOHN@gmail.com', 'TEAM@example.com']


# ============================================================
# STEP 3 - FIND ALL WORDS
# ============================================================
#
# \b
# -> word boundary
#
# \w+
# -> one or more word characters
#
# \b
# -> word boundary
#
# ------------------------------------------------------------


words = re.findall(r"\b\w+\b", text)

# print(words)

# This will return words such as:
#
# John
# bought
# 25
# apples
# ...
#
# Notice that numbers are also matched because numbers are
# considered word characters by \w.


# ============================================================
# STEP 4 - FIND UPPERCASE WORDS
# ============================================================
#
# [A-Z]+
#
# means:
# one or more uppercase letters.
#
# ------------------------------------------------------------


uppercase_words = re.findall(r"\b[A-Z]+\b", text)

# print(uppercase_words)

# Expected:
#
# ['JOHN', 'TEAM']


# ============================================================
# STEP 5 - COUNT EVERYTHING
# ============================================================

number_count = len(numbers)
email_count = len(emails)
word_count = len(words)
uppercase_word_count = len(uppercase_words)


# print(number_count)
# print(email_count)
# print(word_count)
# print(uppercase_word_count)

# You can uncomment these one at a time to check the results.


# ============================================================
# BONUS MINI PROJECT
# SIMPLE LOG ANALYZER
# ============================================================
#
# This one is slightly more challenging.
#
# Imagine a server log:
#
# [INFO] User John logged in.
# [ERROR] Database connection failed.
# [INFO] User Alice logged in.
# [ERROR] File not found.
#
# We want to find:
#
# - INFO messages
# - ERROR messages
#
# ------------------------------------------------------------


logs = """
[INFO] User John logged in.
[ERROR] Database connection failed.
[INFO] User Alice logged in.
[ERROR] File not found.
[INFO] User Bob logged in.
"""


# ============================================================
# FIND INFO
# ============================================================
#
# \[ and \]
#
# are used because [ and ] have special meanings in Regex.
#
# We want the literal text:
#
# [INFO]
#
# ------------------------------------------------------------


info_messages = re.findall(r"\[INFO\]", logs)

# print(info_messages)

# Expected:
#
# ['[INFO]', '[INFO]', '[INFO]']


# ============================================================
# FIND ERROR
# ============================================================

error_messages = re.findall(r"\[ERROR\]", logs)

# print(error_messages)

# Expected:
#
# ['[ERROR]', '[ERROR]']


# ============================================================
# COUNT INFO AND ERROR
# ============================================================

info_count = len(info_messages)
error_count = len(error_messages)

# print(info_count)
# print(error_count)

# Expected:
#
# 3
# 2


# ============================================================
# FIND THE USERS
# ============================================================
#
# We can search for:
#
# "User John"
# "User Alice"
# "User Bob"
#
# Pattern:
#
# User\s+\w+
#
# User
# -> exact word
#
# \s+
# -> one or more spaces
#
# \w+
# -> username
#
# ------------------------------------------------------------


users = re.findall(r"User\s+\w+", logs)

# print(users)

# Expected:
#
# ['User John', 'User Alice', 'User Bob']


# ============================================================
# EXTRACT ONLY THE USERNAMES
# ============================================================
#
# We can use a capture group:
#
# User\s+(\w+)
#
# The parentheses capture only the username.
#
# ------------------------------------------------------------


usernames = re.findall(r"User\s+(\w+)", logs)

# print(usernames)

# Expected:
#
# ['John', 'Alice', 'Bob']


# ============================================================
# FINAL MINI PROJECT SUMMARY
# ============================================================
#
# PROJECT 1:
# Phone Number Extractor
#
# Main Regex:
#
# \b[0-9]{10}\b
#
# Concepts used:
# - \b
# - [0-9]
# - {10}
#
#
# ------------------------------------------------------------
#
# PROJECT 2:
# Email Extractor
#
# Main Regex:
#
# \w+@\w+\.\w+
#
# Concepts used:
# - \w
# - +
# - \.
# - @
#
#
# ------------------------------------------------------------
#
# PROJECT 3:
# Password Checker
#
# Main Regex:
#
# [A-Z]
# [a-z]
# [0-9]
#
# Concepts used:
# - Sets
# - Ranges
# - re.search()
# - len()
#
#
# ------------------------------------------------------------
#
# PROJECT 4:
# Text Analyzer
#
# Main Regex:
#
# \d+
# \w+
# \w+@\w+\.\w+
# [A-Z]+
#
# Concepts used:
# - \d
# - \w
# - +
# - Sets
# - word boundaries
#
#
# ------------------------------------------------------------
#
# BONUS:
# Log Analyzer
#
# Main Regex:
#
# \[INFO\]
# \[ERROR\]
# User\s+(\w+)
#
# Concepts used:
# - Escaping special characters
# - \s
# - \w
# - +
# - ()
# - findall()
#
# ============================================================
#
# THE BIG LESSON:
#
# Don't try to memorize giant Regex patterns.
#
# Build them piece by piece.
#
# For example:
#
# \w+@\w+\.\w+
#
# Start with:
#
# \w+
# -> username
#
# Then:
#
# \w+@
# -> username + @
#
# Then:
#
# \w+@\w+
# -> username + domain
#
# Then:
#
# \w+@\w+\.
# -> domain + dot
#
# Finally:
#
# \w+@\w+\.\w+
# -> complete simple email pattern
#
# This is the best way to learn Regex.
#
# ============================================================