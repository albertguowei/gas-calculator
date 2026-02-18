import subprocess
import os

os.chdir(r'C:\Users\alber\Desktop\hydrogen-calculator')

# Use full path to git
GIT = r'C:\Program Files\Git\bin\git.exe'

# Configure git user
config_commands = [
    f'"{GIT}" config user.email "952104@qq.com"',
    f'"{GIT}" config user.name "albertguowei"',
]

for cmd in config_commands:
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if result.stdout:
        print(result.stdout)
    if result.stderr:
        print(result.stderr)

# Commit
commit_cmd = f'"{GIT}" commit -m "Initial commit: Gas mass calculator v3.0 with CoolProp"'
print(f"Running: {commit_cmd}")
result = subprocess.run(commit_cmd, shell=True, capture_output=True, text=True)
print(result.stdout)
if result.stderr:
    print(result.stderr)

# Show status
result = subprocess.run(f'"{GIT}" status', shell=True, capture_output=True, text=True)
print("\nGit Status:")
print(result.stdout)

# Show log
result = subprocess.run(f'"{GIT}" log --oneline', shell=True, capture_output=True, text=True)
print("\nGit Log:")
print(result.stdout)
