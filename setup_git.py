import subprocess
import os

os.chdir(r'C:\Users\alber\Desktop\hydrogen-calculator')

# Use full path to git
GIT = r'C:\Program Files\Git\bin\git.exe'

commands = [
    f'"{GIT}" init',
    f'"{GIT}" add .',
    f'"{GIT}" commit -m "Initial commit: Gas mass calculator v3.0 with CoolProp"',
]

for cmd in commands:
    print(f"Running: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print(result.stderr)
    print()

# Show status
result = subprocess.run(f'"{GIT}" status', shell=True, capture_output=True, text=True)
print("Git Status:")
print(result.stdout)
