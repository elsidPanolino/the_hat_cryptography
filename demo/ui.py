import tkinter as tk
from tkinter import ttk
import random
import string
from tht.process import encrypt, decrypt
from tkinter import messagebox


def generate_key():
    return ''.join(random.choices(string.ascii_letters + string.digits, k=16))


def binary_to_hex_and_string(binary_input):
    binary_values = binary_input.split()
    hex_output = " ".join(format(int(b, 2), '02X') for b in binary_values)
    string_output = "".join(chr(int(b, 2)) for b in binary_values)
    return hex_output, string_output


class EncryptionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("THT Encryption & Decryption App")
        self.root.geometry("600x600")
        self.root.resizable(False, False)

        # Set modern style and font
        style = ttk.Style()
        style.configure("TLabel", font=("Segoe UI", 12))
        style.configure("TEntry", font=("Segoe UI", 12))
        style.configure("TButton", font=("Segoe UI", 12), padding=6)
        style.configure("TRadiobutton", font=("Segoe UI", 12))
        style.configure("TLabelframe.Label", font=("Segoe UI", 14, "bold"))

        # Encryption Section
        encryption_frame = ttk.LabelFrame(root, text="Encryption")
        encryption_frame.grid(row=0, column=0, padx=20, pady=15, sticky="nsew")

        ttk.Label(encryption_frame, text="Plaintext:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.plaintext_entry = ttk.Entry(encryption_frame, width=50)
        self.plaintext_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(encryption_frame, text="Key:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.key_entry = ttk.Entry(encryption_frame, width=38)
        self.key_entry.grid(row=1, column=1, padx=10, pady=10, sticky="w")
        ttk.Button(encryption_frame, text="Generate Key", command=self.generate_key).grid(row=1, column=2, padx=10, pady=10)

        ttk.Button(encryption_frame, text="Encrypt", command=self.encrypt_text).grid(row=2, column=1, pady=10)

        self.encryption_format = tk.StringVar(value="binary")
        encryption_format_frame = ttk.Frame(encryption_frame)
        encryption_format_frame.grid(row=3, column=0, columnspan=3, pady=5)
        ttk.Radiobutton(encryption_format_frame, text="Text", variable=self.encryption_format, value="text").pack(side="left", expand=True, padx=10)
        ttk.Radiobutton(encryption_format_frame, text="Hex", variable=self.encryption_format, value="hex").pack(side="left", expand=True, padx=10)
        ttk.Radiobutton(encryption_format_frame, text="Binary", variable=self.encryption_format, value="binary").pack(side="left", expand=True, padx=10)

        
        ttk.Label(encryption_frame, text="Ciphertext:").grid(row=4, column=0, padx=10, pady=10, sticky="w")
        self.ciphertext_entry = ttk.Entry(encryption_frame, width=50)
        self.ciphertext_entry.grid(row=4, column=1, padx=10, pady=10)

        # Decryption Section
        decryption_frame = ttk.LabelFrame(root, text="Decryption")
        decryption_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        self.decryption_format = tk.StringVar(value="binary")
        decryption_format_frame = ttk.Frame(decryption_frame)
        decryption_format_frame.grid(row=0, column=0, columnspan=3, pady=5)
        ttk.Radiobutton(decryption_format_frame, text="Text", variable=self.decryption_format, value="text").pack(side="left", expand=True, padx=10)
        ttk.Radiobutton(decryption_format_frame, text="Hex", variable=self.decryption_format, value="hex").pack(side="left", expand=True, padx=10)
        ttk.Radiobutton(decryption_format_frame, text="Binary", variable=self.decryption_format, value="binary").pack(side="left", expand=True, padx=10)

        ttk.Label(decryption_frame, text="Ciphertext:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.decryption_ciphertext_entry = ttk.Entry(decryption_frame, width=50)
        self.decryption_ciphertext_entry.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(decryption_frame, text="Key:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.decryption_key_entry = ttk.Entry(decryption_frame, width=38)
        self.decryption_key_entry.grid(row=2, column=1, padx=10, pady=10, sticky="w")
        ttk.Button(decryption_frame, text="Copy Key", command=self.copy_key).grid(row=2, column=2, padx=10, pady=10)

        ttk.Button(decryption_frame, text="Decrypt", command=self.decrypt_text).grid(row=3, column=1, pady=10)

        ttk.Label(decryption_frame, text="Plaintext:").grid(row=4, column=0, padx=10, pady=10, sticky="w")
        self.decrypted_plaintext_entry = ttk.Entry(decryption_frame, width=50)
        self.decrypted_plaintext_entry.grid(row=4, column=1, padx=10, pady=10)

    def generate_key(self):
        key = generate_key()
        self.key_entry.delete(0, tk.END)
        self.key_entry.insert(0, key)

    def encrypt_text(self):
        plaintext = self.plaintext_entry.get()
        key = self.key_entry.get()
        if not plaintext or not key:
            return

        try:
            binary_ciphertext = encrypt(plaintext, key)
        except ValueError as e:
            messagebox.showerror("Encryption Error", str(e))
            return

        if self.encryption_format.get() == "text":
            ciphertext = "".join(chr(int(b, 2)) for b in binary_ciphertext.split())
        elif self.encryption_format.get() == "hex":
            ciphertext = " ".join(format(int(b, 2), 'x') for b in binary_ciphertext.split())
        else:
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
            if self.decryption_format.get() == "text":
                binary_ciphertext = " ".join(format(ord(c), '08b') for c in ciphertext)
            elif self.decryption_format.get() == "hex":
                binary_ciphertext = " ".join(format(int(c, 16), '08b') for c in ciphertext.split())
            else:
                binary_ciphertext = ciphertext

            plaintext = decrypt(binary_ciphertext, key)
            plaintext = binary_to_hex_and_string(plaintext)[1]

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
