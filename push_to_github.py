import subprocess
import os

os.chdir(r'C:\Users\alber\Desktop\hydrogen-calculator')

GIT = r'C:\Program Files\Git\bin\git.exe'
GH = r'C:\Program Files\GitHub CLI\gh.exe'

print("Initializing git repository...")
result = subprocess.run([GIT, 'init'], capture_output=True, text=True)
print(result.stdout)

print("\nConfiguring git user...")
subprocess.run([GIT, 'config', 'user.email', '952104@qq.com'], capture_output=True)
subprocess.run([GIT, 'config', 'user.name', 'albertguowei'], capture_output=True)

print("\nAdding files...")
result = subprocess.run([GIT, 'add', '.'], capture_output=True, text=True)
print(result.stdout)

print("\nCommitting...")
result = subprocess.run([GIT, 'commit', '-m', 'Gas mass calculator v3.0 with CoolProp'], capture_output=True, text=True)
print(result.stdout)
print(result.stderr)

print("\nCreating GitHub repository and pushing...")
result = subprocess.run(
    [GH, 'repo', 'create', 'gas-calculator', '--public', 
     '--description', 'Gas mass calculator with CoolProp (NIST REFPROP)',
     '--source=.', '--push'],
    capture_output=True, text=True
)
print(result.stdout)
print(result.stderr)

print("\nDone!")
