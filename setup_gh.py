import subprocess
import os

os.chdir(r'C:\Users\alber\Desktop\hydrogen-calculator')

# Use full path to git and gh
GIT = r'C:\Program Files\Git\bin\git.exe'
GH = r'C:\Program Files\GitHub CLI\gh.exe'

# Check gh version
result = subprocess.run(f'"{GH}" --version', shell=True, capture_output=True, text=True)
print("GitHub CLI version:")
print(result.stdout)
print()

# Check auth status
result = subprocess.run(f'"{GH}" auth status', shell=True, capture_output=True, text=True)
print("Auth status:")
print(result.stdout)
print(result.stderr)
