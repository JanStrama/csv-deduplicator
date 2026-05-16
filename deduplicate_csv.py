import csv
import argparse
import os
import sys
import difflib

def main():
    parser = argparse.ArgumentParser(description="Automated CSV Deduplicator")
    parser.add_argument("file_path", help="Path to the input CSV file")
    args = parser.parse_args()

    if not os.path.exists(args.file_path):
        print(f"Error: File '{args.file_path}' not found.")
        sys.exit(1)

    try:
        # Read the CSV file into a list of dictionaries
        with open(args.file_path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            columns = list(reader.fieldnames)
            if not columns:
                print("Error: Could not read column headers.")
                sys.exit(1)
            rows = list(reader)
    except Exception as e:
        print(f"Error reading CSV: {e}")
        sys.exit(1)

    print("Available columns:")
    for i, col in enumerate(columns):
        print(f"[{i}] {col}")

    # Target column
    while True:
        try:
            target_idx_str = input("\nEnter the number of the target column to check for duplicates: ")
            target_idx = int(target_idx_str)
            if 0 <= target_idx < len(columns):
                target_col = columns[target_idx]
                break
            else:
                print("Invalid column number.")
        except ValueError:
            print("Please enter a valid integer.")

    # Threshold
    threshold_str = input("Enter similarity threshold percentage (default 85): ")
    try:
        threshold = float(threshold_str) if threshold_str.strip() else 85.0
    except ValueError:
        print("Invalid number. Using default 85.0.")
        threshold = 85.0

    print(f"\nScanning {len(rows)} rows for duplicates in '{target_col}' with threshold {threshold}%...")
    
    # Dictionary to keep track of removed rows and the reason
    # Key: row index to drop, Value: dict with kept row and score
    to_drop = {}
    n = len(rows)
    
    for i in range(n):
        if i in to_drop:
            continue
        text_i = str(rows[i].get(target_col, "")).strip()
        if not text_i:
            continue
            
        for j in range(i + 1, n):
            if j in to_drop:
                continue
            text_j = str(rows[j].get(target_col, "")).strip()
            if not text_j:
                continue
                
            similarity = difflib.SequenceMatcher(None, text_i.lower(), text_j.lower()).ratio() * 100
            
            if similarity >= threshold:
                # Mark Entry B (j) for removal, saving the original row (i) it matched with
                to_drop[j] = {
                    "kept_row": rows[i],
                    "score": similarity
                }
                print(f"Row {j + 1} marked as duplicate of Row {i + 1} (Score: {similarity:.2f}%)")

    # Split and save
    if to_drop:
        print(f"\nIdentified {len(to_drop)} duplicates to remove.")
        cleaned_rows = [row for idx, row in enumerate(rows) if idx not in to_drop]
        
        removed_rows = []
        log_columns = []
        
        # Build the new columns list for the log file: Col, Col_Original, ...
        for col in columns:
            log_columns.append(col)
            log_columns.append(f"{col}_Original")
        log_columns.append("Similarity_Score")
        
        # Populate the removed rows data
        for idx in to_drop:
            mod_row = {}
            kept = to_drop[idx]["kept_row"]
            for col in columns:
                mod_row[col] = rows[idx].get(col, "")
                mod_row[f"{col}_Original"] = kept.get(col, "")
            mod_row["Similarity_Score"] = f"{to_drop[idx]['score']:.2f}%"
            removed_rows.append(mod_row)
        
        base_name, ext = os.path.splitext(args.file_path)
        cleaned_path = f"{base_name}_deduplicated{ext}"
        removed_path = f"{base_name}_removed_log{ext}"
        
        # Write cleaned
        with open(cleaned_path, mode='w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            writer.writerows(cleaned_rows)
            
        # Write removed (with side-by-side columns)
        with open(removed_path, mode='w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=log_columns)
            writer.writeheader()
            writer.writerows(removed_rows)
            
        print(f"\nSUCCESS!")
        print(f"Cleaned dataset ({len(cleaned_rows)} rows) saved to: {cleaned_path}")
        print(f"Removed duplicates ({len(removed_rows)} rows) saved to: {removed_path}")
    else:
        print("\nNo duplicates found based on the threshold. No files generated.")

if __name__ == '__main__':
    main()
