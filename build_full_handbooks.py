import json
import os

OUT_DIR = "app/src/main/assets/handbook"
os.makedirs(OUT_DIR, exist_ok=True)

# We will implement the complete JSON generators for Python, Java, Rust, CI/CD, and Terraform in python script.
print("Writing build_full_handbooks.py...")
