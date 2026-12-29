# C Lexical Analyzer & Symbol Table Generator

A desktop GUI application built with Python and Tkinter for performing lexical analysis on C source code and generating a symbol table. It tokenizes C code using regular expressions, highlights syntax in the editor, tracks variable declarations and usages, and exports both tokens and symbol tables to text files.

## Features

- **Lexical Analysis**: Tokenizes C code line-by-line into nine token categories:
  - `KEYWORD` (`int`, `float`, `char`, `double`, `void`, `if`, `else`, `while`, `for`, `return`)
  - `FUNCTION` (identifiers followed by `(`)
  - `IDENTIFIER`
  - `OPERATOR` (`+`, `-`, `*`, `/`, `%`, `=`, `<`, `>`, `!`, `&`, `|`, `^`, `~`)
  - `SEPARATOR` (`(`, `)`, `{`, `}`, `[`, `]`, `;`, `,`)
  - `CHAR_LITERAL`
  - `STRING_LITERAL`
  - `NUM_LITERAL`
  - `PREPROCESSOR` (lines starting with `#`)
- **Comment Removal**: Strips single-line (`// ...`) and multi-line (`/* ... */`) comments prior to analysis.
- **Symbol Table Generation**:
  - Tracks declared variables of types `int` (4 bytes), `float` (4 bytes), `char` (1 byte), and `double` (8 bytes).
  - Detects scalar variables, string-initialized `char` arrays (`char label[] = "..."`), and multi-dimensional arrays (e.g., `nums[2][3]`), calculating dimension labels (`Scalar`, `1D`, `2D`, etc.) and total byte sizes.
  - Records declaration line numbers, tracks non-declaration usage lines, and assigns sequential simulated memory addresses starting at `1000` (`0x3e8`), formatted in hexadecimal.
- **Interactive GUI**:
  - Code editor with synchronized line numbers and token-based syntax highlighting.
  - **Load** `.c` files directly from disk (automatically runs analysis on load).
  - **Tokens** tab displaying tokens grouped by line, with a **Filter by token type** search bar.
  - **Symbol Table** tab displaying `Name`, `Type`, `Size`, `Dimension`, `Declaration`, `Usage`, and `Address` in a structured table.
  - **Export Tokens** and **Export Symbol Table** buttons to save formatted `.txt` reports.

## Project Structure

```text
.
├── main.py             # LexicalAnalyzer engine and Tkinter GUI (LexicalAnalyzerApp)
├── test.c              # Sample C program for testing the analyzer
├── tokens.txt          # Example exported token list
├── symble table.txt    # Example exported symbol table
└── readme.txt          # Plain-text project overview
```

## Requirements

- **Python 3** (uses built-in `re`, `tkinter`, and `collections` modules)
- **Optional**: [`ttkthemes`](https://pypi.org/project/ttkthemes/) for the `"arc"` UI theme (falls back to the default Tkinter theme if not installed)

## Getting Started

1. Ensure Python 3 (with Tkinter enabled) is installed.
2. *(Optional)* Install `ttkthemes` for enhanced styling:
   ```bash
   pip install ttkthemes
   ```
3. Run the application:
   ```bash
   python main.py
   ```

## Usage

1. Type or paste C code into the editor, or click **Load** to open a `.c` file (such as `test.c`).
2. Click **Analyze** to tokenize the code, apply syntax highlighting, and build the symbol table. *(Loading a file runs analysis automatically.)*
3. Click **Show Tokens** to view tokens grouped by line in the **Tokens** tab. Use the **Filter by token type** input (e.g., `KEYWORD`, `IDENTIFIER`, `OPERATOR`) and click **Search** to filter results, or **Clear** to reset.
4. Click **Show Symbol Table** to populate the **Symbol Table** tab with variable metadata, usage lines, and hexadecimal memory addresses.
5. Click **Export Tokens** or **Export Symbol Table** to save the outputs as `.txt` files.

## Example Output

Running the analyzer on `test.c` produces symbol table entries with dimensions, sizes, declaration/usage lines, and sequential hex addresses:

| Name    | Type    | Size | Dimension | Declaration | Usage      | Address |
| ------- | ------- | ---- | --------- | ----------- | ---------- | ------- |
| `sum`   | `int`   | 4    | Scalar    | 3           | 13, 20, 21 | `0x3e8` |
| `i`     | `int`   | 4    | Scalar    | 4           | 11, 13     | `0x3ec` |
| `j`     | `int`   | 4    | Scalar    | 4           | 12, 13     | `0x3f0` |
| `nums`  | `int`   | 24   | 2D        | 5           | 13         | `0x3f4` |
| `label` | `char`  | 5    | 1D        | 6           | 21         | `0x40c` |
| `avg`   | `float` | 4    | Scalar    | 7           | 20, 21     | `0x411` |

## Limitations & Scope

Designed for educational use in demonstrating lexical analysis and symbol table construction:

- Supports variable declarations for `int`, `float`, `char`, and `double` only (does not parse `struct`, `typedef`, pointers, or function parameters as separate scoped symbols).
- Uses a flat, global symbol table without block/function scoping.
- Uses single-character regex matching for operators (`+`, `-`, `=`, etc.), so multi-character operators such as `++` or `<=` are tokenized as individual characters.
