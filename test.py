from process import encrypt, decrypt
from utils import binary_to_string, remove_trailing_zeros
from data import data_list
import random
import string

def random_string(length):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

invalid_counter = 0

for i in range(100):
    # plaintext = random_string(random.randint(10, 20))
    plaintext = random_string(128)
    key = random_string(16) 

    ciphertext = remove_trailing_zeros(encrypt(plaintext, key, data_list))
    deciphertext = remove_trailing_zeros(decrypt(ciphertext, key, data_list))

    message = binary_to_string(deciphertext)
    
    print(plaintext, "\n", binary_to_string(ciphertext), "\n")
    if plaintext != message:
        print("Invalid")
        invalid_counter += 1

print(invalid_counter)
