# ============================================================
# PYTHON REGEX (REGULAR EXPRESSIONS)
# ============================================================
#
# Regex = Regular Expression.
#
# A Regular Expression is a pattern used to search inside text.
#
# Think of Regex as a way of telling Python:
# "Look for text that follows THIS pattern."
#
# Python provides the built-in "re" module for Regex.
#
# ============================================================


# ------------------------------------------------------------
# 1. IMPORT THE REGEX MODULE
# ------------------------------------------------------------

import re

# "re" is Python's built-in Regular Expression module.
#
# Once we import it, we can use functions such as:
#
# re.search()
# re.findall()
# re.split()
# re.sub()


# ------------------------------------------------------------
# 2. BASIC re.search()
# ------------------------------------------------------------

txt = "The rain in Spain"

# re.search() looks for a pattern anywhere in the string.
#
# The pattern below:
#
# ^The.*Spain$
#
# can be broken down like this:
#
# ^       -> The text must START with "The"
#
# The     -> Look for the exact word "The"
#
# .*      -> Match any number of characters
#
# Spain   -> Look for "Spain"
#
# $       -> The text must END with "Spain"
#
# So this pattern means:
#
# "The string must start with The and end with Spain."
#
# "The rain in Spain" matches the pattern.

x = re.search("^The.*Spain$", txt)

# re.search() returns a Match object when it finds a match.
# If it does not find a match, it returns None.

# print(x.group())


# ------------------------------------------------------------
# 3. ANOTHER re.search() EXAMPLE
# ------------------------------------------------------------

text = "My phone number is 9876543210"

# \d means "any digit from 0 to 9".
#
# So:
#
# \d+
#
# means:
# "Find one or more digits."

match = re.search(r"\d+", text)

# The "r" before the string is called a raw string.
# It is commonly used with Regex because Regex uses
# backslashes such as \d, \w, \s, etc.

# print(match)

# Expected output:
# 9876543210


# ============================================================
# 4. REGEX FUNCTIONS
# ============================================================
#
# The four important functions from the lesson are:
#
# 1. findall()
# 2. search()
# 3. split()
# 4. sub()
#
# ------------------------------------------------------------


# ------------------------------------------------------------
# 4.1 findall()
# ------------------------------------------------------------

text = "I have 10 apples, 20 oranges, and 30 bananas."

# findall() returns ALL matches as a list.
#
# \d+ means:
# "Find one or more digits."
#
# Therefore, Regex will find:
#
# 10
# 20
# 30

numbers = re.findall(r"\d+", text)

# print(numbers)

# Expected output:
# ['10', '20', '30']


# Another simple example:

text = "cat dog cat bird cat Dog"

# We want to find every occurrence of "cat".

cats = re.findall(r"dog", text)

# print(cats)

# Expected output:
# ['cat', 'cat', 'cat']


# ------------------------------------------------------------
# 4.2 search()
# ------------------------------------------------------------

text = "Python is easy to learn."

# search() looks for a match anywhere in the string.
#
# Here, we are searching for "Python".

result = re.search(r"Python", text)

# If "Python" exists, result will contain a Match object.
# If it doesn't exist, result will be None.

# print(result)

# To get the actual matched text, use .group():

# print(result.group())

# Expected output:
# Python


# IMPORTANT DIFFERENCE:
#
# findall() -> gives you ALL matches.
#
# search() -> gives you the FIRST match it finds.
#
# Example:

text = "cat dog cat cat"

first_cat = re.search(r"cat", text)

# print(first_cat.group())

# Expected output:
# cat


# ------------------------------------------------------------
# 4.3 split()
# ------------------------------------------------------------

text = "apple,banana,orange"

# re.split() splits a string wherever the Regex pattern matches.
#
# Here, the pattern is ",".
#
# Therefore, the string is split at every comma.

fruits = re.split(r",", text)

# print(fruits)

# Expected output:
# ['apple', 'banana', 'orange']


# Another example:

text = "Python   is          a             very easy"

# \s means whitespace.
#
# So \s+ means:
# "one or more spaces/whitespace characters."

words = re.split(r"\s+", text)

# print(words)

# Expected output:
# ['Python', 'is', 'very', 'easy']


# ------------------------------------------------------------
# 4.4 sub()
# ------------------------------------------------------------

text = "I like cats. Cats are cute."

# sub() is used to REPLACE matches.
#
# Syntax:
#
# re.sub(pattern, replacement, string)
#
# Here:
#
# "Cats" -> pattern to find
# "dogs" -> replacement
# text   -> original string

new_text = re.sub(r"Cats", "dogs", text)

# print(new_text)

# Expected output:
# I like cats. dogs are cute.


# Another example:

text = "My number is 12345"

# We can replace all digits with "*".
#
# \d means any digit.
#
# + means one or more.
#
# Therefore \d+ finds "12345".

hidden_number = re.sub(r"\d+", "*****", text)

# print(hidden_number)

# Expected output:
# My number is *****


# ============================================================
# 5. USEFUL REGEX SYMBOLS
# ============================================================
#
# These symbols are worth remembering:
#
# ^       -> starts with
# $       -> ends with
# .       -> any character (except newline by default)
# *       -> zero or more repetitions
# +       -> one or more repetitions
# \d      -> any digit (0-9)
# \w      -> letter, digit, or underscore
# \s      -> whitespace
#
# ------------------------------------------------------------


# Example using ^ and $:

text = "Hello World"

# ^Hello
# means the string must START with "Hello".

result = re.search(r"^Hello", text)

# print(result)

# This matches because "Hello" is at the beginning.


# Example using $:

result = re.search(r"World$", text)

# print(result)


# This matches because "World" is at the end.


# ============================================================
# 6. COMPLETE MINI EXAMPLE
# ============================================================

text = """
My name is John.
My phone number is 9876543210.
I have 25 apples and 10 oranges.
"""

# Find all numbers in the text.

numbers = re.findall(r"\d+", text)

# print(numbers)

# Expected output:
# ['9876543210', '25', '10']


# Find the first number only.

first_number = re.search(r"\d+", text)

# print(first_number.group())

# Expected output:
# 9876543210


# Replace all numbers with "NUMBER".

clean_text = re.sub(r"\d+", "NUMBER", text)

# print(clean_text)

# The numbers will be replaced with:
#
# NUMBER
#
# So the text becomes something like:
#
# My name is John.
# My phone number is NUMBER.
# I have NUMBER apples and NUMBER oranges.


# ============================================================
# 7. QUICK SUMMARY
# ============================================================
#
# re.findall()
# -> Finds ALL matches.
# -> Returns a list.
#
# Example:
# re.findall(r"\d+", "I have 10 cats and 20 dogs")
# -> ['10', '20']
#
#
# re.search()
# -> Finds the FIRST match.
# -> Returns a Match object or None.
#
# Example:
# re.search(r"\d+", "I have 10 cats")
# -> Match object for "10"
#
#
# re.split()
# -> Splits a string wherever the pattern is found.
#
# Example:
# re.split(r",", "A,B,C")
# -> ['A', 'B', 'C']
#
#
# re.sub()
# -> Replaces matches with something else.
#
# Example:
# re.sub(r"\d+", "X", "I have 123")
# -> "I have X"
#
#
# ============================================================
# MOST IMPORTANT IDEA
# ============================================================
#
# Regex is simply a PATTERN.
#
# You create a pattern,
# then tell Python what you want to do with text matching
# that pattern.
#
# For example:
#
# \d+       -> find numbers
# ^Hello    -> starts with Hello
# World$    -> ends with World
# cat       -> find "cat"
#
# And then:
#
# findall() -> find all of them
# search()  -> find the first one
# split()   -> split around them
# sub()     -> replace them
#
# =========================================================================================================================


# ============================================================
# PYTHON REGEX - METACHARACTERS
# ============================================================
#
# Metacharacters are special characters used in Regex.
#
# They do NOT always mean their normal character meaning.
# Instead, they tell Regex HOW to search for a pattern.
#
# The important metacharacters in this lesson are:
#
# []      -> Set of characters
# \       -> Special sequence / escape character
# .       -> Any character
# ^       -> Starts with
# $       -> Ends with
# *       -> Zero or more occurrences
# +       -> One or more occurrences
# ?       -> Zero or one occurrence
# {}      -> Exact number of occurrences
# |       -> Either OR
# ()      -> Group / capture
#
#
# ============================================================


import re


# ============================================================
# 1. [] - SET OF CHARACTERS
# ============================================================
#
# [] allows us to specify a SET of characters.
#
# Example:
#
# [abc]
#
# means:
# "Match either a, b, or c."
#
# It does NOT mean "match abc".
#
# ------------------------------------------------------------


# Example 1:

text = "cat bat rat dog"

# [cbr] means:
# Match c OR b OR r.

matches = re.findall(r"[cbr]at", text)

# print(matches)

# Expected:
# ['cat', 'bat', 'rat']


# Example 2:

text = "apple banana orange"

# [ab] means:
# Match either "a" or "b" at the specified position.
#
# [ab] + "anana"
# will match "banana".

matches = re.findall(r"[ab]anana", text)

# print(matches)

# Expected:
# ['banana']


# Example 3:

text = "I have a cat, dog, and bird."

# [cd] means:
# Match either c OR d.
#
# So:
# [cd]og
#
# can match "dog".

matches = re.findall(r"[cd]og", text)

# print(matches)

# Expected:
# ['dog']


# ------------------------------------------------------------
# RANGE INSIDE []
# ------------------------------------------------------------
#
# You can also use a range.
#
# [a-m]
#
# means:
# Any lowercase letter from a through m.
#
# [0-9]
#
# means:
# Any digit from 0 through 9.


text = "apple zebra mango orange"

matches = re.findall(r"[a-m]+", text)

# print(matches)

# This finds groups containing letters from a to m.
#
# Example idea:
# apple -> matches
# mango -> matches
# zebra -> mostly doesn't match because z is outside a-m.


# ============================================================
# 2. \ - SPECIAL SEQUENCES / ESCAPE CHARACTER
# ============================================================
#
# Backslash "\" is very important in Regex.
#
# It is used to create special sequences.
#
# Some common ones:
#
# \d -> any digit from 0-9
# \D -> anything that is NOT a digit
# \w -> letter, digit, or underscore
# \W -> anything that is NOT a letter, digit, underscore
# \s -> whitespace
# \S -> non-whitespace
#
# It can also be used to escape a special character.
#
# ------------------------------------------------------------


# Example 1: \d

text = "I have 25 apples and 10 oranges."

# \d means one digit.
#
# \d+ means one or more digits.

matches = re.findall(r"\d+", text)

# print(matches)

# Expected:
# ['25', '10']


# Example 2: \w

text = "Hello 10 _ Python_123!"

# \w finds:
# letters
# numbers
# underscore

# matches = re.findall(r"\w+", text)

# print(matches)

# Expected:
# ['Hello', 'Python_123']


# Example 3: \s

text = "Python is easy"

# \s matches whitespace.
#
# There are spaces between the words.

matches = re.findall(r"\s", text)

# print(matches)

# Expected:
# [' ', ' ']


# ============================================================
# 3. . - ANY CHARACTER
# ============================================================
#
# A dot "." means:
#
# "Match any single character."
#
# By default, it does NOT match a newline.
#
# ------------------------------------------------------------


# Example 1:

text = "hello"

# he..o
#
# h -> exact h
# e -> exact e
# . -> any character
# . -> any character
# o -> exact o
#
# "hello" matches.

result = re.search(r"he..o", text)

# print(result.group() if result else None)

# Expected:
# hello


# Example 2:

text = "hero"

# he.o
#
# h -> h
# e -> e
# . -> any one character
# o -> o
#
# "hero" matches.

result = re.search(r"he.o", text)

# print(result.group() if result else None)

# Expected:
# hero


# Example 3:

text = "heat"

# he.t
#
# The "." can match "a".

result = re.search(r"he.t", text)

# print(result.group() if result else None)

# Expected:
# heat


# ============================================================
# 4. ^ - STARTS WITH
# ============================================================
#
# ^ means:
#
# "The string must START with this pattern."
#
# ------------------------------------------------------------


# Example 1:

text = "hello world"

result = re.search(r"^hello", text)

# print(result.group() if result else None)

# Expected:
# hello


# Example 2:

text = "Python is great"

result = re.search(r"^Python", text)

# print(result.group() if result else None)

# Expected:
# Python


# Example 3:

text = "12345 is a number"

# Check whether the string starts with a digit.

result = re.search(r"^\d+", text)

# print(result.group() if result else None)

# Expected:
# 12345


# Important:
#
# "hello world" -> ^hello matches
#
# "say hello world" -> ^hello does NOT match
#
# because "hello" is not at the beginning.


# ============================================================
# 5. $ - ENDS WITH
# ============================================================
#
# $ means:
#
# "The string must END with this pattern."
#
# ------------------------------------------------------------


# Example 1:

text = "hello world"

result = re.search(r"world$", text)

# print(result.group() if result else None)

# Expected:
# world


# Example 2:

text = "I live on planet"

result = re.search(r"planet$", text)

# print(result.group() if result else None)

# Expected:
# planet


# Example 3:

text = "file.pdf"

result = re.search(r"\.pdf$", text)

# print(result.group() if result else None)

# Expected:
# .pdf


# Notice:
#
# We wrote:
#
# \.pdf
#
# instead of:
#
# .pdf
#
# Why?
#
# Because "." has a special Regex meaning.
# "\." tells Regex:
# "I want the actual dot character."


# ============================================================
# 6. * - ZERO OR MORE OCCURRENCES
# ============================================================
#
# * means:
#
# "The previous character/pattern can appear ZERO or more times."
#
# So:
#
# a*
#
# can match:
#
# ""
# "a"
# "aa"
# "aaa"
# "aaaa"
#
# ------------------------------------------------------------


# Example 1:

text = "heeeeeo"

# e* means:
# Match zero or more "e" characters.

result = re.search(r"he*o", text)

# print(result.group() if result else None)

# Expected:
# heeeeeo


# Example 2:

text = "heo"

# e* can match ZERO e characters.
#
# Therefore "heo" also matches.

result = re.search(r"he*o", text)

# print(result.group() if result else None)

# Expected:
# heo


# Example 3:

text = "helloooo"

# o* means:
# Match zero or more "o" characters.

result = re.search(r"helo*", text)

# print(result.group() if result else None)

# Expected:
# hellooo / matching portion depends on the pattern


# ============================================================
# 7. + - ONE OR MORE OCCURRENCES
# ============================================================
#
# + means:
#
# "The previous character/pattern must appear
# ONE or more times."
#
# Difference between * and +:
#
# * -> zero or more
# + -> one or more
#
# ------------------------------------------------------------


# Example 1:

text = "heeeeo"

result = re.search(r"he+o", text)

# print(result.group() if result else None)

# Expected:
# heeeeo


# Example 2:

text = "heo"

# One "e" is enough because + means one or more.

result = re.search(r"he+o", text)

# print(result.group() if result else None)

# Expected:
# heo


# Example 3:

text = "ho"

# There are ZERO "e" characters.
#
# Therefore he+o does NOT match.

result = re.search(r"he+o", text)

# print(result)

# Expected:
# None


# ============================================================
# 8. ? - ZERO OR ONE OCCURRENCE
# ============================================================
#
# ? means:
#
# "The previous character/pattern can appear
# ZERO times or ONE time."
#
# It cannot appear two or more times.
#
# ------------------------------------------------------------


# Example 1:

text = "color"

# "u?" means:
# The letter "u" can exist or not exist.
#
# Therefore "color" matches "colou?r".

result = re.search(r"colou?r", text)

# print(result.group() if result else None)

# Expected:
# color


# Example 2:

text = "colour"

result = re.search(r"colou?r", text)

# print(result.group() if result else None)

# Expected:
# colour


# Example 3:

text = "hello"

# l? means:
# zero or one "l".
#
# The pattern "hel?o" can match "helo",
# but NOT "hello".

result = re.search(r"hel?o", text)

# print(result.group() if result else None)

# Expected:
# None


# ============================================================
# 9. {} - EXACT NUMBER OF OCCURRENCES
# ============================================================
#
# {} lets us specify how many times something should occur.
#
# Example:
#
# {2} -> exactly 2 times
# {3} -> exactly 3 times
# {2,4} -> between 2 and 4 times
#
# ------------------------------------------------------------


# Example 1: Exactly 2 digits

text = "My age is 25"

result = re.search(r"\d{2}", text)

# print(result.group() if result else None)

# Expected:
# 25


# Example 2: Exactly 4 digits

text = "The year is 2026"

result = re.search(r"\d{4}", text)

# print(result.group() if result else None)

# Expected:
# 2026


# Example 3: Between 2 and 4 digits

text = "My code is 123"

result = re.search(r"\d{2,4}", text)

# print(result.group() if result else None)

# Expected:
# 123


# Important:
#
# \d{4}
#
# means exactly 4 digits.
#
# \d{2,4}
#
# means at least 2 and at most 4 digits.


# ============================================================
# 10. | - EITHER / OR
# ============================================================
#
# | means OR.
#
# Example:
#
# cat|dog
#
# means:
# Match "cat" OR "dog".
#
# ------------------------------------------------------------


# Example 1:

text = "I have a cat."

result = re.search(r"cat|dog", text)

# print(result.group() if result else None)

# Expected:
# cat


# Example 2:

text = "I have a dog."

result = re.search(r"cat|dog", text)

# print(result.group() if result else None)

# Expected:
# dog


# Example 3:

text = "The weather falls or stays."

result = re.search(r"falls|stays", text)

# print(result.group() if result else None)

# Expected:
# falls


# The first option that matches is returned by search().


# ============================================================
# 11. () - GROUP / CAPTURE
# ============================================================
#
# Parentheses () are used to GROUP parts of a Regex.
#
# They are especially useful when:
#
# 1. We want to treat multiple characters as one group.
# 2. We want to capture a specific part of the match.
#
# ------------------------------------------------------------


# Example 1: Grouping OR

text = "I like cats"

# Without grouping:
#
# cat|dog
#
# means cat OR dog.
#
# With grouping:
#
# (cat|dog)s
#
# means:
# Match either "cat" or "dog",
# followed by "s".
#
# Therefore:
#
# cats
# dogs
#
# can match.

result = re.search(r"(cat|dog)s", text)

# print(result.group() if result else None)

# Expected:
# cats


# Example 2: Capturing a name

text = "My name is John"

# (John) creates a capture group.
#
# group(0) -> entire match
# group(1) -> first captured group

result = re.search(r"My name is (John)", text)

# print(result.group(0) if result else None)
# print(result.group(1) if result else None)

# Expected:
# My name is John
# John


# Example 3: Capturing parts of a date

text = "Date: 18-08-2026"

# We can create three groups:
#
# (\d{2}) -> day
# (\d{2}) -> month
# (\d{4}) -> year

result = re.search(r"(\d{2})-(\d{2})-(\d{4})", text)

# print(result)
# print(result.group(0) if result else None)
# print(result.group(1) if result else None)
# print(result.group(2) if result else None)
# print(result.group(3) if result else None)

# Expected:
#
# 18-08-2026
# 18
# 08
# 2026


# ============================================================
# 12. COMBINING METACHARACTERS
# ============================================================
#
# The real power of Regex comes from combining
# multiple metacharacters.
#
# ------------------------------------------------------------


# Example 1: Find a 10-digit phone number

text = "Call me at 9876543210."

# \d{10}
#
# \d  -> digit
# {10} -> exactly 10 times
#
# Therefore:
# exactly 10 digits.

result = re.search(r"\d{10}", text)

# print(result.group() if result else None)

# Expected:
# 9876543210


# Example 2: Check if text starts with a number

text = "123 Python"

# ^     -> starts with
# \d+   -> one or more digits

result = re.search(r"^\d+", text)

# print(result.group() if result else None)

# Expected:
# 123


# Example 3: Check a simple email-like pattern

text = "user123@gmail.com"

# This pattern is a simplified example.
#
# \w+       -> one or more letters/numbers/underscore
# @         -> actual @ character
# \w+       -> domain name
# \.        -> actual dot
# \w+       -> domain extension
#
# So it can match:
#
# user123@gmail.com

result = re.search(r"\w+@\w+\.\w+", text)

# print(result.group() if result else None)

# Expected:
# user123@gmail.com


# ============================================================
# 13. QUICK COMPARISON: * vs + vs ?
# ============================================================
#
# This is VERY important.
#
# ------------------------------------------------------------
#
# *
# ZERO or more
#
# a*
#
# Can match:
# ""
# a
# aa
# aaa
#
# ------------------------------------------------------------
#
# +
# ONE or more
#
# a+
#
# Can match:
# a
# aa
# aaa
#
# But NOT an empty string.
#
# ------------------------------------------------------------
#
# ?
# ZERO or ONE
#
# a?
#
# Can match:
# ""
# a
#
# But NOT:
# aa
# aaa
#
# ============================================================


# ============================================================
# 14. QUICK CHEAT SHEET
# ============================================================
#
# Metacharacter       Meaning
# ------------------------------------------------------------
#
# []                  Set of characters
#
# \                   Special sequence / escape character
#
# .                   Any single character
#
# ^                   Starts with
#
# $                   Ends with
#
# *                   Zero or more
#
# +                   One or more
#
# ?                   Zero or one
#
# {}                  Exact number / range of occurrences
#
# |                   OR
#
# ()                  Group / capture
#
# ============================================================


# ============================================================
# 15. FINAL PRACTICE EXAMPLES
# ============================================================
#
# Try to understand the pattern BEFORE uncommenting print().
#
# ------------------------------------------------------------


# Practice 1:
#
# Find all numbers.

text = "I bought 5 apples, 10 bananas and 20 oranges."

result = re.findall(r"\d+", text)

# print(result)

# Expected:
# ['5', '10', '20']


# ------------------------------------------------------------
# Practice 2:
#
# Find words that start with "p".

text = "python programming is powerful"

result = re.findall(r"\bp\w*", text)

# print(result)

# Expected:
# ['python', 'programming', 'powerful']
#
# \b -> word boundary
# p  -> starts with p
# \w* -> zero or more word characters


# ------------------------------------------------------------
# Practice 3:
#
# Check whether a string starts with "Hello"
# and ends with "World".

text = "Hello beautiful World"

result = re.search(r"^Hello.*World$", text)

# print(result.group() if result else None)

# Expected:
# Hello beautiful World
#
# ^Hello -> starts with Hello
# .*     -> anything in the middle
# World$ -> ends with World


# ============================================================
# FINAL IDEA TO REMEMBER
# ============================================================
#
# Metacharacters are simply SPECIAL INSTRUCTIONS for Regex.
#
# []  -> choose from a set
# \d  -> digit
# .   -> any character
# ^   -> beginning
# $   -> ending
# *   -> zero or more
# +   -> one or more
# ?   -> zero or one
# {}  -> exact number
# |   -> OR
# ()  -> group/capture
#
# Once you understand these, you can combine them to create
# much more powerful Regex patterns.
#
# For example:
#
# ^\d{10}$
#
# means:
#
# ^       -> start of string
# \d      -> digit
# {10}    -> exactly 10 digits
# $       -> end of string
#
# In simple terms:
#
# "The ENTIRE string must contain exactly 10 digits."
#
# ====================================================================================================================