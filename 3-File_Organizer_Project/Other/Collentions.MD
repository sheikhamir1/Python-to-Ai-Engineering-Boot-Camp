# Complete Tutorial on Python's `collections` Library

The **`collections`** module is a built-in Python library that provides **specialized container data types**. These data structures are more powerful and convenient than Python's built-in containers (`list`, `tuple`, `dict`, and `set`) for many common programming tasks.

You don't need to install it:

```python
import collections
```

or import individual classes:

```python
from collections import Counter, defaultdict, deque
```

---

# Big Picture

```
Python Standard Library
│
├── Built-in Data Types
│     ├── list
│     ├── tuple
│     ├── dict
│     └── set
│
└── collections Module
      ├── Counter
      ├── defaultdict
      ├── deque
      ├── namedtuple
      ├── OrderedDict
      ├── ChainMap
      ├── UserDict
      ├── UserList
      └── UserString
```

The `collections` module extends Python's built-in containers with specialized versions designed for specific use cases.

---

# Why Does `collections` Exist?

Imagine you want to count words.

Without `Counter`:

```python
words = ["apple", "banana", "apple", "orange", "apple"]

count = {}

for word in words:
    if word in count:
        count[word] += 1
    else:
        count[word] = 1

print(count)
```

Output:

```
{'apple': 3, 'banana': 1, 'orange': 1}
```

With `Counter`:

```python
from collections import Counter

words = ["apple", "banana", "apple", "orange", "apple"]

count = Counter(words)

print(count)
```

Output:

```
Counter({'apple': 3, 'banana': 1, 'orange': 1})
```

Much shorter and easier.

---

# Main Components of `collections`

```
collections
│
├── Counter
├── defaultdict
├── deque
├── namedtuple
├── OrderedDict
├── ChainMap
├── UserDict
├── UserList
└── UserString
```

Let's learn each one.

---

# 1. Counter

## Purpose

Counts how many times each item appears.

Think of it as a frequency counter.

### Example

```python
from collections import Counter

numbers = [1, 2, 2, 3, 3, 3]

count = Counter(numbers)

print(count)
```

Output

```
Counter({3: 3, 2: 2, 1: 1})
```

---

## Access Count

```python
print(count[3])
```

Output

```
3
```

---

## Most Common

```python
from collections import Counter

text = "banana"

counter = Counter(text)

print(counter.most_common())
```

Output

```
[('a', 3), ('n', 2), ('b', 1)]
```

Top 2:

```python
counter.most_common(2)
```

Output

```
[('a',3), ('n',2)]
```

---

## Practical Uses

- Word counting
- Vote counting
- Log analysis
- NLP
- AI text processing

---

# 2. defaultdict

## Problem

Normal dictionary:

```python
student = {}

student["marks"] += 10
```

Error:

```
KeyError
```

Because `"marks"` doesn't exist.

---

## Solution

```python
from collections import defaultdict

student = defaultdict(int)

student["marks"] += 10

print(student)
```

Output

```
defaultdict(<class 'int'>, {'marks': 10})
```

`int()` returns `0` by default.

---

## Different Default Values

### Integer

```python
defaultdict(int)
```

Default:

```
0
```

---

### List

```python
from collections import defaultdict

groups = defaultdict(list)

groups["Python"].append("Ali")
groups["Python"].append("Ahmed")

print(groups)
```

Output

```
{'Python': ['Ali', 'Ahmed']}
```

---

### Set

```python
defaultdict(set)
```

---

### Custom Function

```python
def default_age():
    return 18

student = defaultdict(default_age)
```

---

## Real-World Uses

- Grouping data
- Graph algorithms
- Student records
- AI preprocessing

---

# 3. deque

Pronounced:

```
deck
```

Meaning:

**Double Ended Queue**

```
Front <-------> Back
```

You can insert or remove from **both ends** efficiently.

---

## Create

```python
from collections import deque

d = deque([1,2,3])
```

---

## Add Right

```python
d.append(4)
```

Result

```
1 2 3 4
```

---

## Add Left

```python
d.appendleft(0)
```

Result

```
0 1 2 3 4
```

---

## Remove Right

```python
d.pop()
```

---

## Remove Left

```python
d.popleft()
```

---

## Rotate

```python
d.rotate(1)
```

Example

```
Before

1 2 3 4

After

4 1 2 3
```

---

## Practical Uses

- Browser history
- Undo/Redo
- Task scheduling
- BFS algorithm
- Sliding window problems

---

# 4. namedtuple

Normally

```python
student = ("Ali", 20)
```

Problem

```
student[0]

student[1]
```

Hard to understand.

---

### Solution

```python
from collections import namedtuple

Student = namedtuple("Student", ["name", "age"])

s = Student("Ali", 20)

print(s.name)

print(s.age)
```

Output

```
Ali

20
```

Think of it as a lightweight, immutable class.

---

## Practical Uses

- Coordinates
- Database rows
- API responses
- Configuration data

---

# 5. OrderedDict

## Before Python 3.7

Normal dictionaries did not guarantee insertion order.

`OrderedDict` preserved order.

```python
from collections import OrderedDict

d = OrderedDict()

d["A"] = 1

d["B"] = 2
```

Output

```
A

B
```

---

## Today

Since Python **3.7**, the built-in `dict` preserves insertion order, so `OrderedDict` is less commonly needed. It still offers extra methods such as `move_to_end()` and order-sensitive equality checks.

---

# 6. ChainMap

Combines multiple dictionaries into one logical view.

```python
from collections import ChainMap

dict1 = {"a":1}

dict2 = {"b":2}

combined = ChainMap(dict1, dict2)

print(combined["a"])

print(combined["b"])
```

Output

```
1

2
```

Useful for layered configurations (defaults, environment variables, user settings).

---

# 7. UserDict

Allows creating custom dictionary classes.

```python
from collections import UserDict

class MyDict(UserDict):

    def __setitem__(self, key, value):

        print("Setting", key)

        super().__setitem__(key, value)

d = MyDict()

d["age"] = 20
```

Output

```
Setting age
```

---

# 8. UserList

Custom list.

```python
from collections import UserList

class MyList(UserList):

    pass
```

---

# 9. UserString

Custom string.

```python
from collections import UserString

class MyString(UserString):

    pass
```

---

# Comparison Table

| Feature          | Built-in         | `collections` Alternative | Why Use It?                      |
| ---------------- | ---------------- | ------------------------- | -------------------------------- |
| Count items      | `dict`           | `Counter`                 | Automatic frequency counting     |
| Missing keys     | `dict`           | `defaultdict`             | Default values, no `KeyError`    |
| Queue            | `list`           | `deque`                   | Fast operations on both ends     |
| Immutable record | `tuple`          | `namedtuple`              | Named fields improve readability |
| Ordered mapping  | `dict`           | `OrderedDict`             | Extra order-management methods   |
| Merge mappings   | Multiple `dict`s | `ChainMap`                | Unified view without copying     |
| Custom dict      | Subclass `dict`  | `UserDict`                | Easier customization             |
| Custom list      | Subclass `list`  | `UserList`                | Easier customization             |
| Custom string    | Subclass `str`   | `UserString`              | Easier customization             |

---

# Which Ones Are Most Important?

For interviews, AI engineering, and everyday Python programming, focus on these first:

1. **Counter** ⭐⭐⭐⭐⭐
2. **defaultdict** ⭐⭐⭐⭐⭐
3. **deque** ⭐⭐⭐⭐⭐
4. **namedtuple** ⭐⭐⭐⭐☆
5. **ChainMap** ⭐⭐⭐☆☆
6. **OrderedDict** ⭐⭐☆☆☆ (mostly for legacy code)
7. **UserDict/UserList/UserString** ⭐⭐☆☆☆

---

# How `collections` Is Used in AI and Data Science

- **Counter**: Count words, tokens, labels, or predictions in NLP and machine learning.
- **defaultdict**: Build vocabularies, adjacency lists for graphs, and grouped datasets.
- **deque**: Implement sliding windows, streaming data processing, and breadth-first search.
- **namedtuple**: Represent lightweight records such as coordinates or parsed data.
- **ChainMap**: Combine configuration sources (default settings, config files, environment variables).

---

# Learning Roadmap

```
Python Data Structures
│
├── list
├── tuple
├── dict
├── set
│
└── collections
      │
      ├── Counter
      ├── defaultdict
      ├── deque
      ├── namedtuple
      ├── ChainMap
      ├── OrderedDict
      ├── UserDict
      ├── UserList
      └── UserString
```

Master the built-in containers first, then learn the `collections` types in the order shown above.

---

# Summary

| Class         | Purpose                                  | Common Use Cases                |
| ------------- | ---------------------------------------- | ------------------------------- |
| `Counter`     | Count item frequencies                   | Word counts, analytics, NLP     |
| `defaultdict` | Dictionary with automatic default values | Grouping, graphs, accumulators  |
| `deque`       | Fast double-ended queue                  | Queues, BFS, undo/redo          |
| `namedtuple`  | Tuple with named fields                  | Records, coordinates, API data  |
| `OrderedDict` | Ordered dictionary with extra features   | Legacy code, order manipulation |
| `ChainMap`    | Combine multiple dictionaries            | Configuration management        |
| `UserDict`    | Custom dictionary base class             | Specialized dictionary behavior |
| `UserList`    | Custom list base class                   | Specialized list behavior       |
| `UserString`  | Custom string base class                 | Specialized string behavior     |

### What to learn next

After `typing` and `collections`, the next Python standard library modules that are especially useful for a Generative AI engineer are:

1. `dataclasses`
2. `pathlib`
3. `functools`
4. `itertools`
5. `abc`
6. `enum`
7. `contextlib`
8. `asyncio`
9. `json`
10. `logging`

Together, these modules form the foundation used by modern frameworks such as FastAPI, Pydantic, LangChain, and many AI applications.
