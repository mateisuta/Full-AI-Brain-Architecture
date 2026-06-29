#!/usr/bin/env python3
import json
import os
import shutil
import argparse
import sys

def main():
    parser = argparse.ArgumentParser(description="Robust Data Organizer Core")
    parser.add_argument("--plan", required=True, help="Path to the JSON move plan")
    args = parser.parse_args()

    plan_path = args.plan
    if not os.path.exists(plan_path):
        print(f"[ERROR] Plan file not found: {plan_path}")
        sys.exit(1)

    try:
        with open(plan_path, 'r') as f:
            plan = json.load(f)
    except Exception as e:
        print(f"[ERROR] Failed to parse JSON plan: {e}")
        sys.exit(1)

    moves = plan.get("moves", [])
    if not moves:
        print("[INFO] No moves found in the plan. Exiting.")
        return

    success_count = 0
    fail_count = 0

    for item in moves:
        source = item.get("source")
        target_dir = item.get("target_dir")

        if not source or not target_dir:
            print(f"[WARNING] Skipping invalid entry: {item}")
            fail_count += 1
            continue

        if not os.path.exists(source):
            print(f"[WARNING] Source not found, skipping: {source}")
            fail_count += 1
            continue

        try:
            # Create target directory if it doesn't exist
            os.makedirs(target_dir, exist_ok=True)
            
            target_path = os.path.join(target_dir, os.path.basename(source))
            
            # If the exact file already exists in the destination, append a suffix to avoid overwrite
            if os.path.exists(target_path):
                base, ext = os.path.splitext(os.path.basename(source))
                suffix = 1
                while os.path.exists(target_path):
                    target_path = os.path.join(target_dir, f"{base}_{suffix}{ext}")
                    suffix += 1

            shutil.move(source, target_path)
            print(f"[SUCCESS] Moved: {source} -> {target_path}")
            success_count += 1

        except Exception as e:
            print(f"[ERROR] Failed to move {source} to {target_dir}: {e}")
            fail_count += 1

    print("\n--- Move Summary ---")
    print(f"Total Attempted: {len(moves)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {fail_count}")

if __name__ == "__main__":
    main()
