# Caption Roundtrip Check

Compare a caption CSV before export and after a spreadsheet or editor has saved it again. This offline Python tool reports altered IDs, duplicate keys, missing cues, reordered records, Unicode composition changes and invisible spacing differences. It never rewrites the inputs.

## Quick start

Python 3.9 or newer, standard library only. Run from the directory containing the files.

```sh
python check.py original.csv reopened.csv
python check.py original.csv original.csv
python -m unittest -v
```

The first command deliberately returns exit status 1. In the supplied example, 0042 becomes 42, so two captions now share a key. Fix the ID column from the original before reviewing individual text changes. Row 3 has a decomposed accent and row 4 has a nonbreaking space. Only the accent difference disappears under NFC.

## Input contract

Use UTF-8 CSV with a header containing id and caption. Extra columns are ignored. Each ID must be unique and stable. Quoted line breaks and commas are supported. A row number in the report counts data records from 1, excluding the header. Line endings are normalized when reading files. Do not rely on a displayed leading zero in a spreadsheet. Export and compare the actual values.

## Interpreting results

The JSON report contains locations and classifications without caption text. Status 0 means identical IDs and captions in order, 1 means review is needed, and 2 means invalid input. Missing and added IDs are reported separately because a rename cannot be inferred safely. Duplicate or blank IDs prevent reliable matching for those records. The positional zero-loss hint can be misleading after a sort. Check the original before changing a key.

For a visual example of matching individual characters, see the [InstaScript Unicode subtitle checker](https://instascript.xyz/tools/unicode-subtitle-checker).

See [the review checklist](CHECKLIST.md) and [the synthetic cases](cases.csv). These are constructed fixtures, not accuracy measurements. No network connection or account is required.

## License

MIT.
