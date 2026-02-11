print("PROGRAM STARTED")

import os
import json
import hashlib

HASH_ALGO = "sha256"
TABLE_FILE = "hash_table.json"

def hash_file(filepath):
    h = hashlib.new(HASH_ALGO)
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(8192)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()

def traverse_directory(directory):
    filepaths = []
    for root, _, files in os.walk(directory):
        for name in files:
            full_path = os.path.join(root, name)
            filepaths.append(full_path)
    return sorted(filepaths)

def generate_table(directory):
    directory = os.path.abspath(directory)
    entries = []
    for path in traverse_directory(directory):
        entries.append({
            "filepath": path,
            "hash": hash_file(path)
        })
    data = {
        "algorithm": HASH_ALGO,
        "base_directory": directory,
        "entries": entries
    }
    with open(TABLE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print("Hash table generated")

def validate_hashes(enable_rename_detection=True):
    if not os.path.isfile(TABLE_FILE):
        print("No hash table found. Run option 1 first.")
        return
    with open(TABLE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    directory = data["base_directory"]
    algo = data["algorithm"]
    entries = data["entries"]
    stored_by_path = {e["filepath"]: e["hash"] for e in entries}
    current_files = traverse_directory(directory)
    current_by_path = {}
    hash_to_current_paths = {}
    for path in current_files:
        h = hashlib.new(algo)
        with open(path, "rb") as f2:
            while True:
                chunk = f2.read(8192)
                if not chunk:
                    break
                h.update(chunk)
        digest = h.hexdigest()
        current_by_path[path] = digest
        hash_to_current_paths.setdefault(digest, []).append(path)
    for path, old_hash in stored_by_path.items():
        if path in current_by_path:
            if current_by_path[path] == old_hash:
                print(f"{path} hash is valid")
            else:
                print(f"{path} hash is invalid")
        else:
            print(f"{path} file deleted")
    for path in current_by_path:
        if path not in stored_by_path:
            print(f"{path} new file added")
    if enable_rename_detection:
        deleted_paths = [p for p in stored_by_path if p not in current_by_path]
        new_paths = [p for p in current_by_path if p not in stored_by_path]
        renames = []
        used_new = set()
        for old_path in deleted_paths:
            old_hash = stored_by_path[old_path]
            candidates = hash_to_current_paths.get(old_hash, [])
            for new_path in candidates:
                if new_path in new_paths and new_path not in used_new:
                    renames.append((old_path, new_path))
                    used_new.add(new_path)
                    break
        if renames:
            for old_path, new_path in renames:
                print(f"File name change detected, {old_path} has been renamed to {new_path}")
            for e in entries:
                for old_path, new_path in renames:
                    if e["filepath"] == old_path:
                        e["filepath"] = new_path
            with open(TABLE_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

def main():
    print("1) Generate new hash table")
    print("2) Verify hashes")
    choice = input("Choose 1 or 2: ").strip()
    if choice == "1":
        directory = input("Enter directory path: ").strip()
        if not os.path.isdir(directory):
            print("Invalid directory")
            return
        generate_table(directory)
    elif choice == "2":
        validate_hashes(enable_rename_detection=True)
    else:
        print("Invalid choice")

if __name__ == "__main__":
    main()
