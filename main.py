import platform
import subprocess
import os
from functools import wraps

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
    @wraps(func)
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

from modules import create_app

app = create_app()

@manage_execution_policy
def main():
    app.run(debug=True)

if __name__ == '__main__':
    main()