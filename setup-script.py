import os
import subprocess
import sys
from cryptography.fernet import Fernet
import base64
import hashlib
import platform

venv_dir = 'venv'
requirements_file = 'requirements.txt'

def derive_key_from_passphrase(passphrase: str) -> bytes:
    """Generate a valid Fernet key from the passphrase."""
    hash_object = hashlib.sha256(passphrase.encode())
    derived_key = hash_object.digest()
    key = base64.urlsafe_b64encode(derived_key)
    return key

def decrypt_file(file_path, passphrase):
    """Decrypt an encrypted file using the passcode-derived key."""
    if not os.path.exists(file_path):
        print(f"Error: {file_path} does not exist.")
        return

    key = derive_key_from_passphrase(passphrase)
    cipher_suite = Fernet(key)

    with open(file_path, 'rb') as enc_file:
        encrypted_data = enc_file.read()

    decrypted_data = cipher_suite.decrypt(encrypted_data)

    decrypted_file_path = file_path.replace('.enc', '')
    with open(decrypted_file_path, 'wb') as dec_file:
        dec_file.write(decrypted_data)

    print(f"File {file_path} decrypted as {decrypted_file_path}")

def get_powershell_execution_policy():
    """Get the current PowerShell execution policy."""
    try:
        result = subprocess.run(
            ['powershell', 'Get-ExecutionPolicy', '-Scope', 'CurrentUser'],
            capture_output=True,
            text=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return None

def set_powershell_execution_policy(policy):
    """Set the PowerShell execution policy."""
    try:
        subprocess.run(
            ['powershell', 'Set-ExecutionPolicy', policy, '-Scope', 'CurrentUser', '-Force'],
            check=True
        )
        return True
    except subprocess.CalledProcessError:
        return False

def manage_execution_policy(func):
    """Decorator to manage PowerShell execution policy."""
    def wrapper(*args, **kwargs):
        if platform.system() == 'Windows':
            # Save current policy
            original_policy = get_powershell_execution_policy()
            
            # Set to RemoteSigned temporarily
            if original_policy != 'RemoteSigned':
                print("Temporarily changing PowerShell execution policy...")
                if not set_powershell_execution_policy('RemoteSigned'):
                    print("Warning: Failed to set execution policy")
        
        try:
            # Run the wrapped function
            result = func(*args, **kwargs)
        finally:
            # Restore original policy on Windows
            if platform.system() == 'Windows' and original_policy and original_policy != 'RemoteSigned':
                print("Restoring PowerShell execution policy...")
                set_powershell_execution_policy(original_policy)
        
        return result
    return wrapper

def create_virtualenv():
    """Create a virtual environment."""
    print("Creating virtual environment...")
    subprocess.check_call([sys.executable, "-m", "venv", venv_dir])

def upgrade_pip():
    """Upgrade pip to the latest version."""
    print("Upgrading pip...")
    if platform.system() == 'Windows':
        pip_path = os.path.join(venv_dir, 'Scripts', 'python.exe')
    else:
        pip_path = os.path.join(venv_dir, 'bin', 'python')
    subprocess.check_call([pip_path, '-m', 'pip', 'install', '--upgrade', 'pip'])

def install_requirements():
    """Install dependencies from requirements.txt."""
    if os.path.exists(requirements_file):
        print(f"Installing dependencies from {requirements_file}...")
        
        # Set environment variable for MySQL Connector if on Windows
        if platform.system() == 'Windows':
            os.environ['MYSQL_CONNECTOR'] = r"C:\Program Files\MariaDB\MariaDB Connector C"
        
        # Get the correct pip path based on OS
        if platform.system() == 'Windows':
            pip_path = os.path.join(venv_dir, 'Scripts', 'pip.exe')
        else:
            pip_path = os.path.join(venv_dir, 'bin', 'pip')
        
        # Install wheel first
        subprocess.check_call([pip_path, 'install', 'wheel'])
        
        try:
            subprocess.check_call([pip_path, 'install', '-r', requirements_file])
        except subprocess.CalledProcessError:
            print("Error installing mysqlclient. Attempting alternative installation...")
            subprocess.check_call([pip_path, 'install', 'mysqlclient'])
            subprocess.check_call([pip_path, 'install', '-r', requirements_file])
    else:
        print(f"Error: {requirements_file} not found.")
        sys.exit(1)

@manage_execution_policy
def activate_virtualenv():
    """Activate the virtual environment."""
    if platform.system() == 'Windows':
        activate_script = os.path.join(venv_dir, 'Scripts', 'activate.bat')
    else:  # macOS/Linux
        activate_script = os.path.join(venv_dir, 'bin', 'activate')

    print(f"Activating virtual environment from {activate_script}...")
    subprocess.check_call(activate_script, shell=True)

@manage_execution_policy
def main():
    """Main function to set up the virtual environment and install dependencies."""
    try:
        if len(sys.argv) != 2:
            print("Usage: python setup-script.py <passcode>")
            sys.exit(1)

        passphrase = sys.argv[1]

        # Decrypt the files
        decrypt_file('.env.enc', passphrase)
        decrypt_file('ca.pem.enc', passphrase)

        # Continue with the virtual environment setup
        if not os.path.isdir(venv_dir):
            create_virtualenv()
        else:
            print("Virtual environment already exists.")

        upgrade_pip()
        install_requirements()
        activate_virtualenv()
        print("Setup complete.")
        
    except Exception as e:
        print(f"An error occurred during setup: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()