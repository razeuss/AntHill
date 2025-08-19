from cryptography.fernet import Fernet
import base64
import os
import hashlib

def generate_key_from_passphrase(passphrase):
    # create a SHA-256 hash of the passphrase, then base64 encode it to get a fernet-compatible key
    hashed_passphrase = hashlib.sha256(passphrase.encode()).digest()
    return base64.urlsafe_b64encode(hashed_passphrase[:32])

passphrase = "skibidi"  # passphrase
key = generate_key_from_passphrase(passphrase)
cipher_suite = Fernet(key)

def encrypt_file(file_path):
    """Encrypt a file using the passcode-derived key."""
    if not os.path.exists(file_path):
        print(f"Error: {file_path} does not exist.")
        return

    with open(file_path, 'rb') as file:
        file_data = file.read()

    encrypted_data = cipher_suite.encrypt(file_data)

    encrypted_file_path = file_path + ".enc"
    with open(encrypted_file_path, 'wb') as enc_file:
        enc_file.write(encrypted_data)
    
    print(f"File {file_path} encrypted as {encrypted_file_path}")

def main():
    # list of files to encrypt
    files_to_encrypt = ['.env', 'ca.pem']
    for file in files_to_encrypt:
        encrypt_file(file)

if __name__ == "__main__":
    main()
