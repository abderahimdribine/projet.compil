# Amini Compiler — Version 2

## Requirements
- Python 3.9+
- Flask

## Run on Windows
```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py
```
Open http://127.0.0.1:5000 in your browser.

## Included modules
- `lexer.py`: recognizes language tokens and reports their positions.
- `parser.py`: recursive-descent syntax analysis.
- `semantic.py`: basic semantic checks for declarations, assignments, and identifiers.
- `app.py`: Flask application and analysis endpoint.

The current semantic analyzer is an initial version and should be extended with more type/operator checks before final submission.
