import numpy as np
import random
import string
from math import log2
import matplotlib.pyplot as plt
from scipy.stats import chisquare
from process import encrypt, decrypt
from data import data_list
from utils import remove_trailing_zeros


# Helper function to generate random strings for plaintext and keys
def random_string(length):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


# Function to calculate entropy for hexadecimal pairs
def calculate_entropy_hex(hex_data):
    hex_pairs = [hex_data[i:i+2] for i in range(0, len(hex_data), 2)]
    frequency = {pair: hex_pairs.count(pair) / len(hex_pairs) for pair in set(hex_pairs)}
    entropy = -sum(p * log2(p) for p in frequency.values())
    return entropy


# Frequency analysis of hex pairs
def frequency_analysis(hex_data):
    hex_pairs = [hex_data[i:i+2] for i in range(0, len(hex_data), 2)]
    frequency = {pair: hex_pairs.count(pair) for pair in set(hex_pairs)}
    return frequency


def plot_frequency(frequency):
    plt.bar(frequency.keys(), frequency.values())
    plt.xlabel('Hex Pairs')
    plt.ylabel('Frequency')
    plt.title('Frequency Analysis of Ciphertext (Hex Pairs)')
    plt.show()


# Calculate Hamming distance between two hex strings
def hamming_distance_hex(hex1, hex2):
    max_len = max(len(hex1), len(hex2))
    hex1 = hex1.zfill(max_len)
    hex2 = hex2.zfill(max_len)
    distance = 0
    for i in range(0, len(hex1), 2):
        pair1 = hex1[i:i+2]
        pair2 = hex2[i:i+2]
        if pair1 and pair2:
            distance += bin(int(pair1, 16) ^ int(pair2, 16)).count('1')
        else:
            raise ValueError("Invalid hex pair encountered during Hamming distance calculation.")
    return distance


# Calculate avalanche effect
def avalanche_effect(hex1, hex2):
    distance = hamming_distance_hex(hex1, hex2)
    bit_difference = (distance / (len(hex1) * 4)) * 100
    return bit_difference


# Chi-square test for uniform distribution in hex pairs
def chi_square_test(hex_data):
    hex_pairs = [hex_data[i:i+2] for i in range(0, len(hex_data), 2)]
    observed = [hex_pairs.count(pair) for pair in set(hex_pairs)]
    expected = [len(hex_pairs) / len(set(hex_pairs))] * len(set(hex_pairs))
    chi_stat, p_value = chisquare(observed, f_exp=expected)
    return chi_stat, p_value


# Calculate correlation between plaintext and ciphertext
def calculate_correlation_hex(plaintext, ciphertext_hex):
    plaintext_hex = plaintext.encode('utf-8').hex()
    plain_hex_pairs = [plaintext_hex[i:i+2] for i in range(0, len(plaintext_hex), 2)]
    cipher_hex_pairs = [ciphertext_hex[i:i+2] for i in range(0, len(ciphertext_hex), 2)]
    all_pairs = sorted(set(plain_hex_pairs) | set(cipher_hex_pairs))
    plain_freq = np.array([plain_hex_pairs.count(pair) for pair in all_pairs])
    cipher_freq = np.array([cipher_hex_pairs.count(pair) for pair in all_pairs])
    plain_freq = plain_freq / np.sum(plain_freq)
    cipher_freq = cipher_freq / np.sum(cipher_freq)
    correlation = np.corrcoef(plain_freq, cipher_freq)
    return correlation[0, 1]


def binary_to_hex(binary_string):
    binary_string = binary_string.replace(" ", "")
    binary_string = binary_string.replace("00000000", "")
    binary_string = binary_string.zfill(len(binary_string) + (4 - len(binary_string) % 4) % 4)
    hex_string = hex(int(binary_string, 2))[2:]
    return hex_string.zfill(len(binary_string) // 4)

# Function to run the tests and return average values
def run_tests(num_tests=100):
    entropy_values = []
    avalanche_values = []
    chi_stats = []
    p_values = []
    correlation_values = []
    key_sensitivity_avalanche_values = []  # List to store key sensitivity avalanche effect

    for _ in range(num_tests):
        plaintext = random_string(random.randint(100, 128))  # Random plaintext
        key = random_string(16)  # Random key of length 16
        alt_key = random_string(16)  # Alternative key

        ciphertext = remove_trailing_zeros(encrypt(plaintext, key, data_list))

        alt_ciphertext = remove_trailing_zeros(encrypt(plaintext, alt_key, data_list))

        ciphertext_hex = binary_to_hex(ciphertext)
        alt_ciphertext_hex = binary_to_hex(alt_ciphertext)

        # 1. Entropy calculation
        entropy = calculate_entropy_hex(ciphertext_hex)
        entropy_values.append(entropy)

        # 2. Avalanche effect calculation
        avalanche = avalanche_effect(ciphertext_hex, alt_ciphertext_hex)
        avalanche_values.append(avalanche)

        # 3. Chi-Square Test
        chi_stat, p_value = chi_square_test(ciphertext_hex)
        chi_stats.append(chi_stat)
        p_values.append(p_value)

        # 4. Plaintext-Ciphertext Correlation
        correlation = calculate_correlation_hex(plaintext, ciphertext_hex)
        correlation_values.append(correlation)

        # 5. Key Sensitivity Avalanche Effect
        key_diff_avalanche = avalanche_effect(ciphertext_hex, alt_ciphertext_hex)
        key_sensitivity_avalanche_values.append(key_diff_avalanche)

    # Calculate averages
    avg_entropy = np.mean(entropy_values)
    avg_avalanche = np.mean(avalanche_values)
    avg_chi_stat = np.mean(chi_stats)
    avg_p_value = np.mean(p_values)
    avg_correlation = np.mean(correlation_values)
    avg_key_sensitivity_avalanche = np.mean(key_sensitivity_avalanche_values)  # Average key sensitivity avalanche

    # Print averages
    print(f"Average Entropy: {avg_entropy}")
    print(f"Average Avalanche Effect: {avg_avalanche}%")
    print(f"Average Chi-Square Statistic: {avg_chi_stat}")
    print(f"Average p-value: {avg_p_value}")
    print(f"Average Plaintext-Ciphertext Correlation: {avg_correlation}")
    print(f"Average Key Sensitivity Avalanche Effect: {avg_key_sensitivity_avalanche}%","\n")  # Print the average key sensitivity avalanche effect


# Main function to run the tests
def main():
    run_tests(num_tests=100)


if __name__ == "__main__":
    main()
