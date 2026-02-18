# -*- coding: utf-8 -*-
import subprocess
import os
import sys

os.chdir(r'C:\Users\alber\Desktop\hydrogen-calculator')

GIT = r'C:\Program Files\Git\bin\git.exe'
GH = r'C:\Program Files\GitHub CLI\gh.exe'

def run(cmd, check=True):
    print(f"\n> {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    print(result.stdout)
    if result.stderr and result.returncode != 0:
        print(f"Error: {result.stderr}")
    if check and result.returncode != 0:
        print(f"Command failed with code {result.returncode}")
        return None
    return result.stdout.strip()

print("=" * 60)
print("GitHub Deployment Script")
print("=" * 60)

result = subprocess.run(f'"{GH}" auth status', shell=True, capture_output=True, text=True, encoding='utf-8', errors='ignore')
if "not logged in" in result.stderr.lower():
    print("\n[!] You need to login to GitHub first.")
    print("\nOpening browser for GitHub authentication...")
    print("Please complete the login in the browser window that opens.")
    print()

    # Use PAT-based login (non-interactive)
    print("Option 1: If you have a Personal Access Token (PAT), enter it now.")
    print("Option 2: Press Enter to try web-based login.")
    choice = input("Enter PAT or press Enter: ").strip()

    if choice:
        # Use PAT token
        result = subprocess.run(f'"{GH}" auth login --with-token', shell=True, input=choice, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
    else:
        # Web-based login
        os.system(f'"{GH}" auth login --web --git-protocol https')

    result = subprocess.run(f'"{GH}" auth status', shell=True, capture_output=True, text=True, encoding='utf-8', errors='ignore')
    if "not logged in" in result.stderr.lower():
        print("\nStill not authenticated. Exit.")
        sys.exit(1)

print("\n[OK] GitHub authenticated!")

print("\n" + "=" * 60)
print("Creating GitHub repository...")
print("=" * 60)

result = run(f'"{GH}" repo view gas-calculator', check=False)
if result is None or "not found" in result.lower():
    print("\nCreating new repository 'gas-calculator'...")
    run(f'"{GH}" repo create gas-calculator --public --description "Gas mass calculator with CoolProp"')

result = run(f'"{GIT}" remote -v')
if result and "origin" not in result:
    print("\nAdding remote origin...")
    run(f'"{GIT}" remote add origin https://github.com/albertguowei/gas-calculator.git')

print("\nPushing to GitHub...")
run(f'"{GIT}" branch -M main')
run(f'"{GIT}" push -u origin main')

print("\n" + "=" * 60)
print("[OK] Deployment Complete!")
print("=" * 60)
print("\nRepository: https://github.com/albertguowei/gas-calculator")
print("\nDeploy to Streamlit Cloud:")
print("1. Go to https://share.streamlit.io/")
print("2. Click 'New app'")
print("3. Select 'albertguowei/gas-calculator'")
print("4. Click 'Deploy!'")
