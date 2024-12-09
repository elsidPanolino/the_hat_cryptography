import tkinter as tk
from tkinter import ttk
import random
import string
from process import encrypt, decrypt
from tkinter import messagebox


# # Example encryption and decryption functions
# def encrypt(plaintext, key):
#     # Dummy encryption logic: XOR with key length for demonstration
#     binary = " ".join(format(ord(char) ^ len(key), '08b') for char in plaintext)
#     return binary


# def decrypt(ciphertext, key):
#     # Dummy decryption logic: XOR with key length for demonstration
#     binary_values = ciphertext.split()
#     plaintext = "".join(chr(int(b, 2) ^ len(key)) for b in binary_values)
#     return plaintext


def generate_key():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=16))


def binary_to_hex_and_string(binary_input):
    # Split the binary input into individual bytes (8-bit groups)
    binary_values = binary_input.split()
    
    # Convert binary to hexadecimal
    hex_output = " ".join(format(int(b, 2), '02X') for b in binary_values)
    
    # Convert binary to string (ASCII)
    string_output = "".join(chr(int(b, 2)) for b in binary_values)
    
    return hex_output, string_output

class EncryptionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Encryption & Decryption Demo")

        # Encryption section
        encryption_frame = ttk.LabelFrame(root, text="Encryption")
        encryption_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        ttk.Label(encryption_frame, text="Plaintext:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.plaintext_entry = ttk.Entry(encryption_frame, width=40)
        self.plaintext_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(encryption_frame, text="Key:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.key_entry = ttk.Entry(encryption_frame, width=30)
        self.key_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(encryption_frame, text="Generate Key", command=self.generate_key).grid(row=1, column=2, padx=5, pady=5)

        ttk.Button(encryption_frame, text="Encrypt", command=self.encrypt_text).grid(row=2, column=1, padx=5, pady=10)

        self.encryption_format = tk.StringVar(value="binary")
        ttk.Radiobutton(encryption_frame, text="Text", variable=self.encryption_format, value="text").grid(row=3, column=0, sticky="w")
        ttk.Radiobutton(encryption_frame, text="Hex", variable=self.encryption_format, value="hex").grid(row=3, column=1, sticky="w")
        ttk.Radiobutton(encryption_frame, text="Binary", variable=self.encryption_format, value="binary").grid(row=3, column=2, sticky="w")

        ttk.Label(encryption_frame, text="Ciphertext:").grid(row=4, column=0, padx=5, pady=5, sticky="w")
        self.ciphertext_entry = ttk.Entry(encryption_frame, width=40)
        self.ciphertext_entry.grid(row=4, column=1, padx=5, pady=5)

        # Decryption section
        decryption_frame = ttk.LabelFrame(root, text="Decryption")
        decryption_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        self.decryption_format = tk.StringVar(value="binary")
        ttk.Radiobutton(decryption_frame, text="Text", variable=self.decryption_format, value="text").grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(decryption_frame, text="Hex", variable=self.decryption_format, value="hex").grid(row=0, column=1, sticky="w")
        ttk.Radiobutton(decryption_frame, text="Binary", variable=self.decryption_format, value="binary").grid(row=0, column=2, sticky="w")

        ttk.Label(decryption_frame, text="Ciphertext:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.decryption_ciphertext_entry = ttk.Entry(decryption_frame, width=40)
        self.decryption_ciphertext_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(decryption_frame, text="Key:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.decryption_key_entry = ttk.Entry(decryption_frame, width=30)
        self.decryption_key_entry.grid(row=2, column=1, padx=5, pady=5)
        ttk.Button(decryption_frame, text="Copy Key", command=self.copy_key).grid(row=2, column=2, padx=5, pady=5)

        ttk.Button(decryption_frame, text="Decrypt", command=self.decrypt_text).grid(row=3, column=1, padx=5, pady=10)

        ttk.Label(decryption_frame, text="Plaintext:").grid(row=4, column=0, padx=5, pady=5, sticky="w")
        self.decrypted_plaintext_entry = ttk.Entry(decryption_frame, width=40)
        self.decrypted_plaintext_entry.grid(row=4, column=1, padx=5, pady=5)

    def generate_key(self):
        key = generate_key()
        self.key_entry.delete(0, tk.END)
        self.key_entry.insert(0, key)

    def encrypt_text(self):
        plaintext = self.plaintext_entry.get()
        key = self.key_entry.get()
        if not plaintext or not key:
            return

        binary_ciphertext = encrypt(plaintext, key)

        if self.encryption_format.get() == "text":
            ciphertext = "".join(chr(int(b, 2)) for b in binary_ciphertext.split())
        elif self.encryption_format.get() == "hex":
            ciphertext = " ".join(format(int(b, 2), 'x') for b in binary_ciphertext.split())
        else:  # binary
            ciphertext = binary_ciphertext

        self.ciphertext_entry.delete(0, tk.END)
        self.ciphertext_entry.insert(0, ciphertext)

    def decrypt_text(self):
        ciphertext = self.decryption_ciphertext_entry.get()
        key = self.decryption_key_entry.get()

        if not ciphertext or not key:
            messagebox.showerror("Error", "Ciphertext and Key cannot be empty.")
            return

        try:
            # Convert ciphertext to binary based on the selected data type
            if self.decryption_format.get() == "text":
                binary_ciphertext = " ".join(format(ord(c), '08b') for c in ciphertext)
            elif self.decryption_format.get() == "hex":
                binary_ciphertext = " ".join(format(int(c, 16), '08b') for c in ciphertext.split())
            else:  # binary
                binary_ciphertext = ciphertext

            # Decrypt the binary ciphertext
            plaintext = decrypt(binary_ciphertext, key)
            plaintext = binary_to_hex_and_string(plaintext)[1]

            # Display the plaintext result
            self.decrypted_plaintext_entry.delete(0, tk.END)
            self.decrypted_plaintext_entry.insert(0, plaintext)
        except ValueError as e:
            messagebox.showerror("Decryption Error", f"An error occurred during decryption:\n{str(e)}")
        except Exception as e:
            messagebox.showerror("Unexpected Error", f"An unexpected error occurred:\n{str(e)}")

    def copy_key(self):
        key = self.key_entry.get()
        self.decryption_key_entry.delete(0, tk.END)
        self.decryption_key_entry.insert(0, key)


if __name__ == "__main__":
    root = tk.Tk()
    app = EncryptionApp(root)
    root.mainloop()
