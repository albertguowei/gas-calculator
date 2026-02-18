import subprocess
import os

os.chdir(r'C:\Users\alber\Desktop\hydrogen-calculator')

GH = r'C:\Program Files\GitHub CLI\gh.exe'
GIT = r'C:\Program Files\Git\bin\git.exe'

# Try to login with web browser (non-interactive mode)
# This will open a browser for authentication
print("Attempting GitHub authentication...")
print("If a browser window opens, please complete the login process.")
print()

# Run gh auth login with web - this requires user interaction
result = subprocess.run(
    f'"{GH}" auth login --web --git-protocol https',
    shell=True,
    text=True
)

print("\nAuth process completed.")
print("Checking auth status...")

result = subprocess.run(f'"{GH}" auth status', shell=True, capture_output=True, text=True)
print(result.stdout)
print(result.stderr)
