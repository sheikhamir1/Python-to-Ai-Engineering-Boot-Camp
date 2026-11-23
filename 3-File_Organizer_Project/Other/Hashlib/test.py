import hashlib

# text = "My Name Is Rohan Ali" 

# hash_object = hashlib.sha256(text.encode())
# hash1 = hash_object.hexdigest()
# print(hash1)

# print(hash_object.digest())


# text = "My Name Is Rohan Ali" 
# binary_result = ' '.join(format(ord(char),'08b') for char in text)
# # print(binary_result)
# normal_string = ''.join(chr(int(b, 2)) for b in binary_result.split())
# print(normal_string)

# MD5 , SHA1, SHA244 , SHA256, BLAKE2

# print(hashlib.algorithms_available)

# x = hashlib.md5(text.encode())
# print(x.hexdigest())

# x = hashlib.sha1(text.encode())
# print(x.hexdigest())

# x = hashlib.sha512(text.encode())
# print(x.hexdigest())

# -----------------------------------------------------

# import hashlib

# with open("report.txt", "rt") as file:
#     data = file.read()

# hash_value = hashlib.sha256(data.encode()).hexdigest()

# print(hash_value)

# 20GB file

# import hashlib

# hash_object = hashlib.sha256()

# with open("movie.mp4", "rb") as file:
#     while chunk := file.read(4096):
#         hash_object.update(chunk)

# print(hash_object.hexdigest())


from pathlib import Path

print(Path.home() / '.file_organizer.log')