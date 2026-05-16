# CSV Deduplicator

An interactive and automated Python script to deduplicate CSV files using fuzzy string matching. It is specifically designed to handle literature research exports (like from EBSCO, IEEE, arXiv, ACM) that have varying column structures.

## Features

- **Agnostic to Column Structure**: Dynamically reads your CSV headers and asks which column to use for deduplication (e.g., `Title`, `Abstract`).
- **Fuzzy Matching**: Uses Python's built-in `difflib.SequenceMatcher` to find approximate matches, which is perfect for catching slight differences in titles or abstracts.
- **Automated Processing**: After you select the target column and similarity threshold, it automatically processes the entire file.
- **Side-by-Side Review Log**: Generates a rich log file where every removed row's columns are placed side-by-side with the columns of the original (kept) entry, along with a `Similarity_Score`. This makes manual review incredibly fast and easy.
- **Zero Dependencies**: Uses only standard Python 3 libraries (`csv`, `argparse`, `os`, `sys`, `difflib`). No need to `pip install` anything.

## Usage

1. Open your terminal.
2. Run the script and pass the path to your CSV file as an argument:

```bash
python deduplicate_csv.py /path/to/your/file.csv
```

3. The script will list all available columns. Enter the number corresponding to the column you want to check for duplicates (e.g., `title`).
4. Enter the similarity threshold percentage (default is 85%).
5. The script will scan the file and output two new files in the same directory as your input file:
   - `file_deduplicated.csv`: Your new, clean dataset.
   - `file_removed_log.csv`: The list of duplicates that were removed, formatted for easy side-by-side comparison.

## Example

```bash
$ python deduplicate_csv.py arXiv_Artikel.csv
Available columns:
[0] searchKey
[1] Titel
[2] Autoren
[3] Abstract

Enter the number of the target column to check for duplicates: 1
Enter similarity threshold percentage (default 85): 90

Scanning 150 rows for duplicates in 'Titel' with threshold 90.0%...
Row 14 marked as duplicate of Row 2 (Score: 92.40%)
...
SUCCESS!
Cleaned dataset (135 rows) saved to: arXiv_Artikel_deduplicated.csv
Removed duplicates (15 rows) saved to: arXiv_Artikel_removed_log.csv
```
