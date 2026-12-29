C Lexical Analyzer & Symbol Table Generator
Project Overview
This project is a C Lexical Analyzer and Symbol Table Generator built with Python and Tkinter. It provides a graphical user interface (GUI) that allows users to input or load C source code files, perform lexical analysis, and visualize the resulting tokens and symbol table.

Features
Lexical Analysis:
Parses C source code to identify keywords, identifiers, operators, literals, separators, and preprocessors.

Symbol Table Generation:
Extracts declared variables including their types, sizes, dimensions (for arrays), declaration lines, usage lines, and assigns memory addresses.

Code Input Options:
Enter C code manually or load .c files directly via the GUI.

Token and Symbol Visualization:
Displays tokens and symbol table entries in separate tabs for easy inspection.

Export Capability:
Export tokens and symbol tables to text files for further use or documentation.

Comment Removal:
Supports removal of single-line (//) and multi-line (/* ... */) comments before analysis.

Technologies Used
Python 3

Tkinter for GUI

Regular expressions (re module) for lexical parsing

How to Use
Run the application.

Enter C code manually or load a C source file using the Load button.

Click Analyze to perform lexical analysis.

View tokens and symbol table in their respective tabs.

Export tokens or symbol table if needed.

Project Scope
This tool is designed for educational purposes and helps students and developers understand how lexical analyzers and symbol tables work in the context of C programming. It can be extended to support more complex language constructs or integrated into larger compiler projects.