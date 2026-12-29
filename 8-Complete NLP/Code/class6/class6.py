# ============================================================
# PYTHON REGEX - SETS
# ============================================================
#
# A Regex SET is a group of characters written inside:
#
# [ ]
#
# Example:
#
# [abc]
#
# means:
# "Match ONE character that is either a, b, or c."
#
# IMPORTANT:
#
# [abc] does NOT mean "match the word abc".
#
# It means:
# "At this position, match either a OR b OR c."
#
# ============================================================
#
# In this file we will learn:
#
# [arn]       -> a, r, or n
# [a-n]       -> any lowercase letter from a to n
# [^arn]      -> anything EXCEPT a, r, n
# [0123]      -> 0, 1, 2, or 3
# [0-9]       -> any digit
# [0-5][0-9] -> two-digit number from 00 to 59
# [a-zA-Z]    -> any lowercase OR uppercase letter
# [+]         -> actual + character
#
#
# ============================================================


import re


# ============================================================
# 1. [arn] - MATCH a, r, OR n
# ============================================================
#
# [arn] means:
#
# Match ONE character that is:
#
# a
# r
# OR
# n
#
# ------------------------------------------------------------


# Example 1:

text = "rain"

matches = re.findall(r"[arn]", text)

# print(matches)

# Expected:
# ['r', 'a', 'n']
#
# "i" is not included because i is not inside [arn].


# Example 2:

text = "banana"

matches = re.findall(r"[arn]", text)

# print(matches)

# Expected:
# ['a', 'n', 'n', 'a']
#
# Every a, r, or n is returned.


# Example 3:

text = "hello world"

matches = re.findall(r"[arn]", text)

# print(matches)

# Expected:
# ['r']
#
# Only "r" belongs to the set [arn].


# IMPORTANT:
#
# [arn]
#
# means:
# a OR r OR n
#
# It does NOT mean:
# "find the exact word arn."


# ============================================================
# 2. [a-n] - RANGE FROM a TO n
# ============================================================
#
# A hyphen "-" inside a set can define a RANGE.
#
# [a-n]
#
# means:
#
# Any lowercase letter from a through n.
#
# This includes:
#
# a b c d e f g h i j k l m n
#
# ------------------------------------------------------------


# Example 1:

text = "apple"

matches = re.findall(r"[a-n]", text)

# print(matches)

# Expected:
# ['a', 'p', 'p', 'l', 'e']
#
# Wait!
#
# "p" is NOT between a and n.
#
# Therefore the actual expected result is:
#
# ['a', 'l', 'e']
#
# Always remember that p is outside the a-n range.


# Example 2:

text = "python"

matches = re.findall(r"[a-n]", text)

# print(matches)

# Expected:
# ['h', 'n']
#
# p, y, t, o are outside a-n.
# h and n are inside a-n.


# Example 3:

text = "abcdefghijklmno"

matches = re.findall(r"[a-n]", text)

# print(matches)

# Expected:
# ['a', 'b', 'c', 'd', 'e', 'f', 'g',
#  'h', 'i', 'j', 'k', 'l', 'm', 'n']
#
# "o" is not included.


# ============================================================
# 3. [^arn] - ANYTHING EXCEPT a, r, OR n
# ============================================================
#
# The ^ character has a special meaning when it appears
# immediately after [.
#
# [^arn]
#
# means:
#
# "Match any character EXCEPT a, r, or n."
#
# ------------------------------------------------------------


# Example 1:

text = "rain"

matches = re.findall(r"[^arn]", text)

# print(matches)

# Expected:
# ['i']
#
# r -> excluded
# a -> excluded
# i -> allowed
# n -> excluded


# Example 2:

text = "banana"

matches = re.findall(r"[^arn]", text)

# print(matches)

# Expected:
# []
#
# Every character in "banana" is either:
# a, n, or b?
#
# IMPORTANT:
# "b" IS allowed because b is NOT a, r, or n.
#
# Therefore the correct result is:
# ['b']
#
# The Regex checks every character individually.


# Example 3:

text = "hello"

matches = re.findall(r"[^arn]", text)

# print(matches)

# Expected:
# ['h', 'e', 'l', 'l', 'o']
#
# None of these characters are a, r, or n.


# IMPORTANT:
#
# [arn]
# -> ONLY a, r, n
#
# [^arn]
# -> EVERYTHING EXCEPT a, r, n
#
# The ^ here means NOT.


# ============================================================
# 4. [0123] - MATCH 0, 1, 2, OR 3
# ============================================================
#
# This set contains four specific digits:
#
# 0
# 1
# 2
# 3
#
# It will NOT match:
#
# 4
# 5
# 6
# 7
# 8
# 9
#
# ------------------------------------------------------------


# Example 1:

text = "0123456789"

matches = re.findall(r"[0123]", text)

# print(matches)

# Expected:
# ['0', '1', '2', '3']


# Example 2:

text = "I have 123 apples and 456 oranges."

matches = re.findall(r"[0123]", text)

# print(matches)

# Expected:
# ['1', '2', '3']
#
# The digits 4, 5, and 6 are not included.


# Example 3:

text = "Room 102"

matches = re.findall(r"[0123]", text)

# print(matches)

# Expected:
# ['1', '0', '2']


# ============================================================
# 5. [0-9] - ANY DIGIT FROM 0 TO 9
# ============================================================
#
# [0-9] is a range.
#
# It means:
#
# Any single digit from 0 through 9.
#
# This is similar to:
#
# \d
#
# for the usual ASCII digits.
#
# ------------------------------------------------------------


# Example 1:

text = "My age is 25"

matches = re.findall(r"[0-9]", text)

# print(matches)

# Expected:
# ['2', '5']


# Example 2:

text = "2026"

matches = re.findall(r"[0-9]", text)
# matches = re.findall(r"\d+", text)

# print(matches)

# Expected:
# ['2', '0', '2', '6']


# Example 3:

text = "abc123xyz456"

matches = re.findall(r"[0-9]+", text)

# print(matches)

# Expected:
# ['123', '456']
#
# [0-9] -> one digit
#
# [0-9]+ -> one or more digits


# ============================================================
# 6. [0-5][0-9] - TWO-DIGIT NUMBERS FROM 00 TO 59
# ============================================================
#
# This is a VERY useful example because it shows how
# multiple sets can be combined.
#
# [0-5]
#
# means the FIRST digit can only be:
#
# 0, 1, 2, 3, 4, or 5
#
# [0-9]
#
# means the SECOND digit can be:
#
# 0 through 9
#
# Together:
#
# [0-5][0-9]
#
# matches:
#
# 00
# 01
# 02
# ...
# 09
# 10
# 11
# ...
# 59
#
# But NOT:
#
# 60
# 75
# 99
#
# ------------------------------------------------------------


# Example 1:

text = "The time is 25 minutes."

matches = re.findall(r"[0-5][0-9]", text)

# print(matches)

# Expected:
# ['25']


# Example 2:

text = "05 12 30 59 60 75"

matches = re.findall(r"[0-5][0-9]", text)

# print(matches)

# Expected:
# ['05', '12', '30', '59']
#
# 60 is rejected because its first digit is 6.
# 75 is rejected because its first digit is 7.


# Example 3:

text = "00 09 10 45 59"

matches = re.findall(r"[0-5][0-9]", text)

# print(matches)

# Expected:
# ['00', '09', '10', '45', '59']


# IMPORTANT:
#
# This pattern is useful for the MINUTES part of a time:
#
# 00 through 59
#
# But remember:
# This alone does not validate a complete time like 12:45.


# ============================================================
# 7. [a-zA-Z] - LOWERCASE OR UPPERCASE LETTER
# ============================================================
#
# [a-z]
# -> lowercase letters
#
# [A-Z]
# -> uppercase letters
#
# [a-zA-Z]
# -> lowercase OR uppercase letters.
#
# ------------------------------------------------------------


# Example 1:

text = "Hello123"

matches = re.findall(r"[a-zA-Z]", text)

# print(matches)

# Expected:
# ['H', 'e', 'l', 'l', 'o']
#
# Numbers are not included.


# Example 2:

text = "Python"

matches = re.findall(r"[a-zA-Z]+", text)

# print(matches)

# Expected:
# ['Python']


# Example 3:

text = "ABC123xyz"

matches = re.findall(r"[a-zA-Z]+", text)

# print(matches)

# Expected:
# ['ABC', 'xyz']


# IMPORTANT:
#
# [a-zA-Z]+
#
# means:
#
# "Find one or more uppercase or lowercase letters."


# ============================================================
# 8. [+] - MATCH THE ACTUAL + CHARACTER
# ============================================================
#
# Some characters have special meanings in Regex.
#
# For example:
#
# +
# *
# .
# |
# (
# )
# $
# {
# }
#
# But inside a SET [ ],
# many of these characters lose their special meaning.
#
# Therefore:
#
# [+]
#
# means:
#
# "Find the actual + character."
#
# ------------------------------------------------------------


# Example 1:

text = "5+5=10"

matches = re.findall(r"[+]", text)

# print(matches)

# Expected:
# ['+']


# Example 2:

text = "10+20+30"

matches = re.findall(r"[+]", text)

# print(matches)

# Expected:
# ['+', '+']


# Example 3:

text = "5-3+2"

matches = re.findall(r"[+]", text)

# print(matches)

# Expected:
# ['+']


# You could also escape the +:
#
# r"\+"
#
# Both of these can be used to match a literal plus:
#
# [+]
# \+
#
# ============================================================


# ============================================================
# 9. IMPORTANT DIFFERENCE:
#    [] VS NORMAL REGEX CHARACTERS
# ============================================================
#
# This is VERY important.
#
# [abc]
#
# means:
# "Match ONE character: a, b, or c."
#
# But:
#
# abc
#
# means:
# "Match the exact sequence abc."
#
# ------------------------------------------------------------


# Example 1:

text = "apple"

result = re.search(r"[abc]", text)

# print(result.group() if result else None)

# Expected:
# a
#
# It finds the first character from the set a/b/c.


# Example 2:

text = "apple"

result = re.search(r"abc", text)

# print(result.group() if result else None)

# Expected:
# None
#
# "abc" does not appear as a complete sequence.


# Example 3:

text = "abc"

result = re.search(r"abc", text)

# print(result.group() if result else None)

# Expected:
# abc


# ============================================================
# 10. COMBINING SETS WITH +
# ============================================================
#
# Sets normally match ONE character.
#
# If you want multiple characters, you can combine the set
# with +.
#
# Example:
#
# [a-z]+
#
# means:
#
# "One or more lowercase letters."
#
# ------------------------------------------------------------


# Example 1:

text = "hello"

result = re.search(r"[a-z]+", text)

# print(result.group() if result else None)

# Expected:
# hello


# Example 2:

text = "hello123world"

matches = re.findall(r"[a-z]+", text)

# print(matches)

# Expected:
# ['hello', 'world']


# Example 3:

text = "ABC python xyz"

matches = re.findall(r"[a-z]+", text)

# print(matches)

# Expected:
# ['python', 'xyz']
#
# ABC is uppercase, so it does not match [a-z].


# ============================================================
# 11. COMBINING MULTIPLE SETS
# ============================================================
#
# You can combine sets to build more specific patterns.
#
# Example:
#
# [A-Z][a-z]+
#
# means:
#
# First character -> uppercase letter
# Remaining characters -> lowercase letters
#
# This can be useful for simple names such as:
#
# John
# Alice
# Python
#
# ------------------------------------------------------------


# Example 1:

text = "John"

result = re.search(r"[A-Z][a-z]+", text)

# print(result.group() if result else None)

# Expected:
# John


# Example 2:

text = "Alice Bob"

matches = re.findall(r"[A-Z][a-z]+", text)

# print(matches)

# Expected:
# ['Alice', 'Bob']


# Example 3:

text = "john Alice JOHN"

matches = re.findall(r"[A-Z][a-z]+", text)

# print(matches)

# Expected:
# ['Alice']
#
# "john" starts with lowercase.
# "JOHN" has no lowercase letters after the first character.


# ============================================================
# 12. NEGATIVE SETS WITH A RANGE
# ============================================================
#
# You can also use ^ with a range.
#
# [^0-9]
#
# means:
#
# "Any character that is NOT a digit."
#
# ------------------------------------------------------------


# Example 1:

text = "abc123"

matches = re.findall(r"[^0-9]+", text)

# print(matches)

# Expected:
# ['abc']


# Example 2:

text = "Hello123World"

matches = re.findall(r"[^0-9]+", text)

# print(matches)

# Expected:
# ['Hello', 'World']


# Example 3:

text = "12345"

matches = re.findall(r"[^0-9]+", text)

# print(matches)

# Expected:
# []
#
# Every character is a digit.


# ============================================================
# 13. SETS + SPECIAL SEQUENCES
# ============================================================
#
# Sets can also be combined with other Regex features.
#
# Example:
#
# [0-9]{4}
#
# means:
#
# Four digits.
#
# ------------------------------------------------------------


# Example 1:

text = "Year: 2026"

result = re.search(r"[0-9]{4}", text)

# print(result.group() if result else None)

# Expected:
# 2026


# Example 2:

text = "PIN: 1234"

result = re.search(r"[0-9]{4}", text)

# print(result.group() if result else None)

# Expected:
# 1234


# Example 3:

text = "Numbers: 12 123 1234"

matches = re.findall(r"[0-9]{4}", text)

# print(matches)

# Expected:
# ['1234']


# ============================================================
# 14. SETS + ^ AND $
# ============================================================
#
# We can use sets together with ^ and $.
#
# Example:
#
# ^[0-9]+$
#
# means:
#
# ^       -> start of string
# [0-9]+  -> one or more digits
# $       -> end of string
#
# In simple terms:
#
# "The ENTIRE string must contain only digits."
#
# ------------------------------------------------------------


# Example 1:

text = "12345"

result = re.search(r"^[0-9]+$", text)

# print(bool(result))

# Expected:
# True


# Example 2:

text = "123abc"

result = re.search(r"^[0-9]+$", text)

# print(result)
# print(bool(result))

# Expected:
# False


# Example 3:

text = "987654"

result = re.search(r"^[0-9]+$", text)

# print(bool(result))

# Expected:
# True


# ============================================================
# 15. PRACTICAL EXAMPLE - SIMPLE PHONE NUMBER
# ============================================================
#
# Suppose we want exactly 10 digits.
#
# We can use:
#
# ^[0-9]{10}$
#
# Explanation:
#
# ^          -> beginning
# [0-9]      -> any digit
# {10}       -> exactly 10 digits
# $          -> ending
#
# ------------------------------------------------------------


# Example 1:

phone = "9876543210"

result = re.search(r"^[0-9]{10}$", phone)

# print(bool(result))

# Expected:
# True


# Example 2:

phone = "12345"

result = re.search(r"^[0-9]{10}$", phone)

# print(bool(result))

# Expected:
# False


# Example 3:

phone = "9876543210abc"

result = re.search(r"^[0-9]{10}$", phone)

# print(bool(result))

# Expected:
# False


# ============================================================
# 16. PRACTICAL EXAMPLE - SIMPLE TIME
# ============================================================
#
# We can use:
#
# [0-5][0-9]
#
# for minutes.
#
# Example:
#
# 12:30
#
# Hour -> 12
# Minute -> 30
#
# A simplified 24-hour time pattern can be:
#
# (?:[01][0-9]|2[0-3]):[0-5][0-9]
#
# We won't focus on the (?:...) part yet.
# The important SET idea is:
#
# [0-5][0-9]
#
# ------------------------------------------------------------


# Example 1:

time = "12:30"

result = re.search(r"[0-9]{2}:[0-5][0-9]", time)

# print(result.group() if result else None)

# Expected:
# 12:30


# Example 2:

time = "09:45"

result = re.search(r"[0-9]{2}:[0-5][0-9]", time)

# print(result.group() if result else None)

# Expected:
# 09:45


# Example 3:

time = "18:59"

result = re.search(r"[0-9]{2}:[0-5][0-9]", time)

# print(result.group() if result else None)

# Expected:
# 18:59


# ============================================================
# 17. SET CHEAT SHEET
# ============================================================
#
# [arn]
# -> Match a, r, or n.
#
# ------------------------------------------------------------
#
# [a-n]
# -> Match lowercase letters from a through n.
#
# ------------------------------------------------------------
#
# [^arn]
# -> Match anything EXCEPT a, r, and n.
#
# ------------------------------------------------------------
#
# [0123]
# -> Match 0, 1, 2, or 3.
#
# ------------------------------------------------------------
#
# [0-9]
# -> Match any digit from 0 through 9.
#
# ------------------------------------------------------------
#
# [0-5][0-9]
# -> Match a two-digit number from 00 through 59.
#
# ------------------------------------------------------------
#
# [a-zA-Z]
# -> Match lowercase OR uppercase letters.
#
# ------------------------------------------------------------
#
# [+]
# -> Match an actual + character.
#
# ============================================================


# ============================================================
# 18. THE MOST IMPORTANT RULES TO REMEMBER
# ============================================================
#
# RULE 1:
#
# [] means "choose one character from this set."
#
# Example:
#
# [abc]
#
# -> a OR b OR c
#
#
# RULE 2:
#
# A hyphen creates a range.
#
# Example:
#
# [a-z]
#
# -> a through z
#
#
# RULE 3:
#
# ^ immediately after [ means NOT.
#
# Example:
#
# [^0-9]
#
# -> anything except a digit
#
#
# RULE 4:
#
# You can combine sets.
#
# Example:
#
# [0-5][0-9]
#
# -> two-digit numbers from 00 to 59
#
#
# RULE 5:
#
# You can combine a SET with +, *, ?, or {}.
#
# Example:
#
# [0-9]+
# -> one or more digits
#
# [a-z]*
# -> zero or more lowercase letters
#
# [A-Z]?
# -> zero or one uppercase letter
#
# [0-9]{4}
# -> exactly four digits
#
# ============================================================


# ============================================================
# FINAL MINI PRACTICE
# ============================================================
#
# Try to predict the result BEFORE uncommenting print().
#
# ------------------------------------------------------------


# Practice 1:
# Find all uppercase letters.

text = "Hello PYTHON World"

result = re.findall(r"[A-Z]+", text)

# print(result)

# Expected:
# ['H', 'P', 'Y', 'T', 'H', 'O', 'N', 'W']


# ------------------------------------------------------------


# Practice 2:
# Find all lowercase words.

text = "Hello python world PYTHON"

result = re.findall(r"[a-z]+", text)

# print(result)

# Expected:
# ['ello', 'python', 'world']
#
# Notice:
# "Hello" produces "ello" because H is uppercase.


# ------------------------------------------------------------


# Practice 3:
# Find all numbers.

text = "There are 10 cats, 20 dogs and 30 birds."

result = re.findall(r"[0-9]+", text)

# print(result)

# Expected:
# ['10', '20', '30']


# ------------------------------------------------------------


# Practice 4:
# Check whether the string contains ONLY letters.

text = "Python"

result = re.search(r"^[a-zA-Z]+$", text)

# print(bool(result))

# Expected:
# True


# ------------------------------------------------------------


# Practice 5:
# Check whether the string contains ONLY digits.

text = "123456"

result = re.search(r"^[0-9]+$", text)

# print(bool(result))

# Expected:
# True


# ------------------------------------------------------------


# Practice 6:
# Find + characters.

text = "10+20+30"

result = re.findall(r"[+]", text)

# print(result)

# Expected:
# ['+', '+']


# ============================================================
# FINAL IDEA
# ============================================================
#
# Regex SETS are mainly about choosing characters.
#
# [abc]
# -> a, b, or c
#
# [a-z]
# -> any lowercase letter
#
# [A-Z]
# -> any uppercase letter
#
# [0-9]
# -> any digit
#
# [^abc]
# -> anything except a, b, c
#
# [a-zA-Z]
# -> any letter
#
# [0-5][0-9]
# -> two digits from 00 to 59
#
# [+]
# -> actual + character
#
# The biggest thing to remember:
#
# [] = "ONE character from this set"
#
# Then use:
#
# +   -> one or more
# *   -> zero or more
# ?   -> zero or one
# {}  -> exact number
#
# to control HOW MANY characters you want.
#
# ============================================================