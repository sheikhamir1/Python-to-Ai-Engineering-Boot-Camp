# Python `hashlib` Library

The `hashlib` module is one of the most important security-related libraries in Python. It is used to create **hashes (digital fingerprints)** of data.

Hashing is used everywhere:

- Password storage
- File verification
- Git
- Blockchain
- Digital signatures
- Data integrity checking
- APIs
- Cryptography

If you become an AI Engineer or Backend Developer, you'll encounter hashing frequently.

---

# Big Picture Context

Let's first understand where `hashlib` fits in Python.

```text
Python
│
├── Standard Library
│
├── File Handling
├── JSON
├── Logging
├── Datetime
│
├── Security
│   ├── hashlib   ← You are Here
│   ├── hmac
│   ├── secrets
│   └── ssl
│
├── Networking
├── Cryptography
└── Web Development
```

Notice:

> **`hashlib` is not an encryption library.**

Its purpose is hashing, which is different from encryption.

---

# What is Hashing?

Hashing is the process of converting data of **any size** into a fixed-size value called a **hash** or **digest**.

Example:

Input:

```text
Hello World
```

Hash (SHA256):

```text
a591a6d40bf420404a011733cfb7b190...
```

The output is always the same for the same input.

---

# What is a Hash?

A hash is like a **digital fingerprint** of data.

Example:

```text
File

↓

Hash Function

↓

Hash Value
```

Example:

```text
report.pdf

↓

SHA256

↓

7b502c3a1f48...
```

Instead of comparing entire files, you can compare their hashes.

If the hashes match, the files are almost certainly identical.

---

# Why Do We Need Hashing?

Suppose you download Ubuntu Linux.

```
ubuntu.iso
```

Size:

```
5.6 GB
```

How do you know the download wasn't corrupted?

The Ubuntu website provides:

```
SHA256:

a6d3b8...
```

You calculate the hash of your downloaded file.

If both hashes match:

```text
Official Hash

↓

a6d3b8...

=

Your Hash

↓

a6d3b8...
```

The file is intact.

If they differ:

The file was changed or corrupted.

This process is called **integrity verification**.

---

# Properties of a Good Hash Function

A cryptographic hash function has several important properties.

## 1. Deterministic

The same input always produces the same output.

```text
Python

↓

SHA256

↓

same hash every time
```

---

## 2. Fast

Even a 10 GB file can be hashed relatively quickly.

---

## 3. Fixed-Length Output

Input:

```text
A
```

Output:

```
64 hexadecimal characters (SHA256)
```

Input:

```text
A very long book...
```

Output:

```
Still 64 hexadecimal characters
```

The output length never changes for a given algorithm.

---

## 4. One-Way Function

Hashing cannot be reversed.

Example:

```text
Password

↓

Hash

↓

5e88489...
```

From the hash alone, you cannot recover the original password.

---

## 5. Avalanche Effect

Changing one character completely changes the hash.

Input:

```text
hello
```

Hash:

```
2cf24d...
```

Input:

```text
Hello
```

Hash:

```
185f8d...
```

Although only one letter changed, the hashes are completely different.

---

# Hashing vs Encryption

Many beginners confuse these.

| Hashing                      | Encryption                                     |
| ---------------------------- | ---------------------------------------------- |
| One-way                      | Two-way                                        |
| Cannot recover original data | Can decrypt with a key                         |
| Used for verification        | Used for protecting data in transit or storage |
| No secret key                | Uses encryption/decryption keys                |

Example:

Encryption:

```text
Message

↓

Encrypt

↓

Encrypted Message

↓

Decrypt

↓

Original Message
```

Hashing:

```text
Message

↓

Hash

↓

Hash Value

×

Cannot recover original message
```

---

# Importing `hashlib`

```python
import hashlib
```

---

# Creating Your First Hash

```python
import hashlib

text = "Hello World"

hash_object = hashlib.sha256(text.encode())

print(hash_object.hexdigest())
```

Output:

```
a591a6d40bf420404a011733cfb7b190...
```

---

# Why `encode()`?

Hash functions work with **bytes**, not strings.

Python string:

```python
"Hello"
```

Bytes:

```python
b"Hello"
```

Convert using:

```python
text.encode()
```

Usually UTF-8 is used.

Equivalent:

```python
text.encode("utf-8")
```

---

# Hash Object

```python
hash_object = hashlib.sha256(...)
```

creates a **hash object**.

It stores the internal state while computing the hash.

---

# `hexdigest()`

Returns the hash as hexadecimal.

```python
hash_object.hexdigest()
```

Example:

```
a591a6d40bf420404a011733cf...
```

---

# `digest()`

Returns raw bytes.

```python
hash_object.digest()
```

Output:

```python
b'\xa5\x91\xa6...'
```

Used in cryptographic protocols.

---

# Supported Algorithms

Python supports many hash algorithms.

```text
MD5

SHA1

SHA224

SHA256

SHA384

SHA512

SHA3

BLAKE2
```

You can see available algorithms:

```python
import hashlib

print(hashlib.algorithms_available)
```

---

# MD5

```python
hashlib.md5(data)
```

Output size:

```
128 bits
```

Hex length:

```
32 characters
```

**Not secure for cryptographic use.**

Still used for:

- Duplicate file detection
- Checksums
- Legacy systems

---

# SHA1

```python
hashlib.sha1(data)
```

Output:

```
160 bits
```

Also considered insecure for collision resistance.

---

# SHA256

Most commonly used today.

```python
hashlib.sha256(data)
```

Output:

```
256 bits
```

Hex length:

```
64 characters
```

Widely used for:

- Software downloads
- Blockchain
- Password hashing (with additional techniques)
- Digital signatures
- APIs

---

# SHA512

```python
hashlib.sha512(data)
```

Output:

```
512 bits
```

Hex length:

```
128 characters
```

---

# BLAKE2

Python also provides:

```python
hashlib.blake2b()

hashlib.blake2s()
```

BLAKE2 is designed to be fast and secure and is often preferred over MD5 or SHA-1 for new applications.

---

# Hashing a File

Instead of hashing text:

```python
import hashlib

with open("report.pdf", "rb") as file:
    data = file.read()

hash_value = hashlib.sha256(data).hexdigest()

print(hash_value)
```

Notice:

```python
"rb"
```

means **read binary mode**.

Always hash files as bytes.

---

# Hashing Large Files

Don't do this:

```python
data = file.read()
```

for a 20 GB file.

Instead:

```python
import hashlib

hash_object = hashlib.sha256()

with open("movie.mp4", "rb") as file:
    while chunk := file.read(4096):
        hash_object.update(chunk)

print(hash_object.hexdigest())
```

This reads the file in small chunks, making it memory-efficient.

---

# `update()`

Instead of hashing everything at once:

```python
hash_object.update(data)
```

You can hash data piece by piece.

Example:

```python
hash_object.update(b"Hello")
hash_object.update(b" ")
hash_object.update(b"World")
```

Result is identical to hashing:

```python
b"Hello World"
```

---

# Password Hashing

Suppose user password:

```
MyPassword123
```

Store:

```text
MyPassword123
```

❌ Never do this.

Instead store:

```text
e7cf3ef4f17c3999...
```

Now even if someone steals the database, they don't immediately see the original password.

**Important:** In real applications, **do not use plain `hashlib.sha256()` for password storage**. Use dedicated password hashing algorithms such as `bcrypt`, `scrypt`, `argon2`, or `hashlib.pbkdf2_hmac()` because they are designed to resist brute-force attacks.

---

# Verifying Password

Registration:

```text
Password

↓

Hash

↓

Store Hash
```

Login:

```text
Entered Password

↓

Hash Again

↓

Compare Hashes
```

If hashes match:

Login succeeds.

---

# Digital Fingerprints

Imagine two files.

```
report1.pdf

report2.pdf
```

Compare hashes:

```
SHA256(report1)

=

SHA256(report2)
```

Very likely identical.

Different hashes:

Files differ.

---

# Real AI Engineer Use Cases

## Verify Dataset

Download:

```
train.zip
```

Verify:

```python
hashlib.sha256(...)
```

to ensure the dataset wasn't corrupted.

---

## Verify AI Models

Downloaded:

```
llama.gguf
```

Compare SHA256 against the value published by the provider before using the model.

---

## Cache Keys

Many AI frameworks create hashes of:

```text
Configuration

↓

Hash

↓

Cache Folder Name
```

If the configuration changes, a new cache is generated automatically.

---

## Deduplicate Files

Hash:

```
photo1.jpg

photo2.jpg
```

Same hash:

Probably duplicate files.

---

# Common Methods

| Method        | Purpose                      |
| ------------- | ---------------------------- |
| `sha256()`    | Create SHA256 hash object    |
| `sha512()`    | Create SHA512 hash object    |
| `md5()`       | Create MD5 hash object       |
| `sha1()`      | Create SHA1 hash object      |
| `update()`    | Add more data to the hash    |
| `digest()`    | Return raw bytes             |
| `hexdigest()` | Return hexadecimal string    |
| `copy()`      | Clone the current hash state |

---

# Performance Considerations

For small strings:

```python
hashlib.sha256(data).hexdigest()
```

is perfectly fine.

For large files:

Use:

```python
update()
```

with chunks.

This avoids loading the entire file into memory.

---

# Best Practices

- Prefer **SHA-256** or stronger algorithms for integrity verification.
- Avoid **MD5** and **SHA-1** for security-sensitive applications because they have known collision weaknesses.
- Always hash files in binary mode (`"rb"`).
- For large files, use `update()` with chunks.
- Never store plaintext passwords.
- Never use plain SHA-256 alone for password storage; use `bcrypt`, `scrypt`, `Argon2`, or `PBKDF2` instead.

---

# Summary

| Topic             | Description                                                  |
| ----------------- | ------------------------------------------------------------ |
| `hashlib`         | Python's built-in cryptographic hashing library              |
| Hash              | Fixed-size digital fingerprint of data                       |
| Hashing           | Converts data into a fixed-size digest                       |
| `sha256()`        | Most commonly used secure hash algorithm                     |
| `md5()`           | Fast but not secure for cryptographic purposes               |
| `sha1()`          | Legacy algorithm, no longer recommended for security         |
| `update()`        | Incrementally hash data                                      |
| `digest()`        | Return raw bytes                                             |
| `hexdigest()`     | Return hexadecimal string                                    |
| File Verification | Compare hashes to detect corruption or tampering             |
| Password Storage  | Use dedicated password hashing algorithms, not plain SHA-256 |

# What to Learn Next

After mastering `hashlib`, the next security-related libraries to learn are:

1. `hmac` – Message authentication using a secret key
2. `secrets` – Secure random numbers, tokens, and passwords
3. `base64` – Encode and decode binary data for text-based transport
4. `bcrypt` / `argon2-cffi` – Secure password hashing
5. `cryptography` – Encryption, digital signatures, and certificates
6. SSL/TLS concepts for secure network communication

Understanding these libraries will give you a strong foundation in Python security and prepare you for backend development, cloud applications, and AI systems that handle sensitive data.
