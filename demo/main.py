import sys

from tht.process import encrypt, decrypt
from tht.utils import binary_to_string, string_to_binary, binary_to_hex

# Ciphertext contains characters the default Windows console encoding cannot print.
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# message  = "Elsid Rick L Panolino"
# key = "23124ersb"

# message = input("Enter message: ")
message = "nvYxr6vMkayIy9IzauAMuOUxPjJE46yx8D6he1CBgf6WN0Zf6A09lqRWBDoLcgXABlkyGzvTNACE5Og2QiH0mNGK1T3DZArKCpKK7MhK2UAXczQ4sj55ucKHUhqbGoCtOuoZM2ULGccvkVoIAVTppLggGkVglgTr7KKxhMWEb1KZbhgyv6qG1m1GQcNFCbASzCZQFLb"
# key = input("Enter key: ")
key = "cIaAVLfFcfFIQIzq"

print("Original message in binary:\n", string_to_binary(message))
print("Original message: ", message, "\n")

ciphertext = encrypt(message, key)
deciphertext = decrypt(ciphertext, key)

print("Ciphertext in binary: \n",ciphertext)
print("Ciphered Hex: ", binary_to_hex(ciphertext),"\n\n")
print("Ciphered text: ", binary_to_string(ciphertext),"\n\n")

print("Deciphertext in binary: \n",deciphertext)
print("Deciphered Hex: ", binary_to_hex(deciphertext))
print("Deciphered text: ", binary_to_string(deciphertext))


