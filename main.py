import re
import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox
from tkinter import ttk
from collections import defaultdict


class LexicalAnalyzer:
    def __init__(self):
        self.tokens = []
        self.symbol_table = []
        self.current_line = 0
        self.address_counter = 1000  # Starting memory address

    def analyze(self, code):
        self.tokens = []
        self.symbol_table = []
        self.current_line = 0
        self.address_counter = 1000
        
        # Remove comments first
        code = self.remove_comments(code)
        
        # Process each line
        for line_num, line in enumerate(code.split('\n'), 1):
            self.current_line = line_num
            self.process_line(line.strip())
        
        # Process symbol usage lines
        self.process_symbol_usage(code)
    
    def remove_comments(self, code):
        # Remove single-line comments
        code = re.sub(r'//.*', '', code)
        # Remove multi-line comments
        code = re.sub(r'/\*.*?\*/', '', code, flags=re.DOTALL)
        return code
    
    def get_type_size(self, var_type):
        sizes = {
            'int': 4,
            'float': 4,
            'char': 1,
            'double': 8
        }
        return sizes.get(var_type, 4)  # Default to 4 if type unknown
    
    def get_array_info(self, var_name, var_type, line):
        """Returns (dimension, total_size) for array declarations"""
        if var_type == 'char' and re.search(rf'{var_name}\s*\[\s*\]\s*=\s*".*"', line):
            string_init = re.search(rf'{var_name}\s*\[\s*\]\s*=\s*"(.*)"', line).group(1)
            size = len(string_init)
            return ("1D", size)

        # Match patterns like matrix[2][3] or ch[5]
        pattern = rf'{var_name}(\s*(\[\s*\d+\s*\])+)'  # e.g., matrix[2][3]
        match = re.search(pattern, line)

        if not match:
            return ("Scalar", self.get_type_size(var_type))

        # Find all sizes in the brackets
        sizes = re.findall(r'\[\s*(\d+)\s*\]', match.group(1))
        dimension = len(sizes)
        
        total_size = self.get_type_size(var_type)
        for size in sizes:
            total_size *= int(size)

        return (f"{dimension}D", total_size)
    
    def process_line(self, line):
        # Token patterns
        patterns = [
            ('KEYWORD', r'\b(int|float|char|double|void|if|else|while|for|return)\b'),
            ('FUNCTION', r'\b([a-zA-Z_][a-zA-Z0-9_]*)\s*(?=\()'),
            ('IDENTIFIER', r'\b(?![0-9])(?<!\')([a-zA-Z_][a-zA-Z0-9_]*)(?!\')\b'),
            ('OPERATOR', r'[+\-*/%=<>!&|^~]'),
            ('SEPARATOR', r'[(){}\[\];,]'),
            ('CHAR_LITERAL', r'\'.?\''),
            ('STRING_LITERAL', r'\".*?\"'),
            ('NUM_LITERAL', r'\b\d+\.?\d*\b'),
            ('PREPROCESSOR', r'^\s*#.*')
        ]
        
        token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in patterns)
        
        declaration_type = None
        in_declaration = False
        potential_vars = []
        
        for match in re.finditer(token_regex, line):
            token_type = match.lastgroup
            token_value = match.group(token_type)
            
            self.tokens.append((token_value, token_type, self.current_line))
            
            # Start of declaration
            if token_type == 'KEYWORD' and token_value in ['int', 'float', 'char', 'double']:
                declaration_type = token_value
                in_declaration = True
                potential_vars = []
                continue
                
            if in_declaration:
                if token_type == 'IDENTIFIER':
                    if not (token_value.startswith("'") and token_value.endswith("'")):
                        # Get array info
                        dimension, size = self.get_array_info(token_value, declaration_type, line)
                        potential_vars.append((token_value, declaration_type, dimension, size))
                elif token_value == '=':
                    continue  # Skip initialization
                elif token_value in ',;':
                    # Add variables to symbol table
                    for var_name, var_type, dimension, size in potential_vars:
                        if not any(entry['name'] == var_name for entry in self.symbol_table):
                            self.symbol_table.append({
                                'name': var_name,
                                'type': var_type,
                                'size': size,
                                'dimension': dimension,
                                'declaration_line': self.current_line,
                                'usage_lines': [],
                                'address': self.address_counter  # Store as integer
                            })
                            self.address_counter += size
                    
                    if token_value == ';':
                        in_declaration = False
    
    def process_symbol_usage(self, code):
        # Find all lines where symbols are used (not in declarations)
        for entry in self.symbol_table:
            var_name = entry['name']
            decl_line = entry['declaration_line']
            
            # Find all lines containing the variable name (excluding declaration)
            for line_num, line in enumerate(code.split('\n'), 1):
                if line_num != decl_line and var_name in line:
                    # More precise check to avoid matching similar names
                    if re.search(rf'(?<![\w]){var_name}(?![\w])', line):
                        if line_num not in entry['usage_lines']:
                            entry['usage_lines'].append(line_num)

class LexicalAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("C Code Lexical Analyzer")
        self.root.geometry("1000x700")
        
        self.analyzer = LexicalAnalyzer()
        
        self.create_widgets()
    
    def create_widgets(self):
        # Code input frame (line numbers + editor)
        code_frame = tk.Frame(self.root)
        code_frame.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)
        
        # Line numbers
        self.line_numbers = tk.Text(code_frame, width=5, padx=3, takefocus=0, border=0,
                                    background='lightgray', state='disabled', wrap='none')
        self.line_numbers.pack(side=tk.LEFT, fill=tk.Y)
        
        # Code input
        self.code_input = tk.Text(code_frame, width=120, height=15, wrap=tk.NONE)
        self.code_input.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Scrollbar for code input
        scrollbar = tk.Scrollbar(code_frame, orient=tk.VERTICAL, command=self.sync_scroll)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.code_input.config(yscrollcommand=scrollbar.set)
        self.line_numbers.config(yscrollcommand=scrollbar.set)
        
        # Bind key release to update line numbers and syntax highlighting
        self.code_input.bind('<KeyRelease>', lambda event: [self.update_line_numbers(), self.highlight_syntax()])
        
        # Buttons frame
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Analyze", command=self.analyze_code).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Load", command=self.load_file).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Show Tokens", command=self.show_tokens).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Show Symbol Table", command=self.show_symbol_table).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Export Tokens", command=self.export_tokens).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Export Symbol Table", command=self.export_symbol_table).pack(side=tk.LEFT, padx=5)
        
        # Output notebook
        self.notebook = tk.ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # ---------------- Tokens Tab ----------------
        self.tokens_tab = tk.Frame(self.notebook)
        
        # Search frame for token filtering
        search_frame = tk.Frame(self.tokens_tab)
        search_frame.pack(fill=tk.X, padx=5, pady=5)

        tk.Label(search_frame, text="Filter by token type:").pack(side=tk.LEFT)
        self.token_search_entry = tk.Entry(search_frame)
        self.token_search_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Search", command=self.filter_tokens).pack(side=tk.LEFT, padx=5)
        tk.Button(search_frame, text="Clear", command=self.show_tokens).pack(side=tk.LEFT, padx=5)

        # Tokens ScrolledText (below search box)
        self.tokens_text = scrolledtext.ScrolledText(self.tokens_tab, width=120, height=20, wrap=tk.NONE)
        self.tokens_text.pack(fill=tk.BOTH, expand=True)

        self.notebook.add(self.tokens_tab, text="Tokens")
        
        # ---------------- Symbol Table Tab ----------------
        self.symbol_tab = tk.Frame(self.notebook)
        self.symbol_tree = tk.ttk.Treeview(self.symbol_tab, columns=('Name', 'Type', 'Size', 'Dimension', 'Declaration', 'Usage', 'Address'), show='headings')
        
        # Configure columns
        columns = [
            ('Name', 100),
            ('Type', 80),
            ('Size', 60),
            ('Dimension', 80),
            ('Declaration', 100),
            ('Usage', 150),
            ('Address', 80)
        ]
        
        for col, width in columns:
            self.symbol_tree.heading(col, text=col)
            self.symbol_tree.column(col, width=width, anchor=tk.CENTER)
        
        # Add scrollbar
        scrollbar_sym = tk.ttk.Scrollbar(self.symbol_tab, orient=tk.VERTICAL, command=self.symbol_tree.yview)
        self.symbol_tree.configure(yscroll=scrollbar_sym.set)
        scrollbar_sym.pack(side=tk.RIGHT, fill=tk.Y)
        self.symbol_tree.pack(fill=tk.BOTH, expand=True)
        
        self.notebook.add(self.symbol_tab, text="Symbol Table")


    def filter_tokens(self):
        filter_text = self.token_search_entry.get().strip().upper()
        if not self.analyzer.tokens:
            messagebox.showwarning("Warning", "No tokens found. Please analyze the code first.")
            return

        self.tokens_text.delete(1.0, tk.END)

        # Organize tokens by line
        tokens_by_line = defaultdict(list)
        for token, token_type, line_num in self.analyzer.tokens:
            if filter_text == "" or token_type == filter_text:
                tokens_by_line[line_num].append((token, token_type))

        if not tokens_by_line:
            self.tokens_text.insert(tk.END, f"No tokens of type '{filter_text}' found.\n")
            return

        # Display tokens
        for line_num in sorted(tokens_by_line.keys()):
            self.tokens_text.insert(tk.END, f"Line {line_num}:\n")
            for token, token_type in tokens_by_line[line_num]:
                self.tokens_text.insert(tk.END, f"  {token:20} {token_type}\n")
            self.tokens_text.insert(tk.END, "\n")
    
    # Scroll sync function
    def sync_scroll(self, *args):
        self.code_input.yview(*args)
        self.line_numbers.yview(*args)
    
    # Update line numbers
    def update_line_numbers(self):
        self.line_numbers.config(state='normal')
        self.line_numbers.delete('1.0', tk.END)
        line_count = int(self.code_input.index('end-1c').split('.')[0])
        lines_string = "\n".join(str(i) for i in range(1, line_count + 1))
        self.line_numbers.insert('1.0', lines_string)
        self.line_numbers.config(state='disabled')
    
    def analyze_code(self):
        code = self.code_input.get("1.0", tk.END)
        self.analyzer.analyze(code)
        self.highlight_syntax()
        self.update_line_numbers()
        messagebox.showinfo("Success", "Code analysis completed!")
    
    def highlight_syntax(self):
        # Remove previous tags
        for tag in self.code_input.tag_names():
            self.code_input.tag_remove(tag, '1.0', tk.END)
        
        TOKEN_COLORS = {
            'KEYWORD': 'blue',
            'FUNCTION': 'cyan',
            'IDENTIFIER': 'red',
            'OPERATOR': 'black',
            'SEPARATOR': 'orange',
            'CHAR_LITERAL': 'green',
            'STRING_LITERAL': 'green',
            'NUM_LITERAL': 'purple',
            'PREPROCESSOR': 'brown'
        }
        
        code_text = self.code_input.get('1.0', tk.END)
        lines = code_text.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            line_tokens = [t for t in self.analyzer.tokens if t[2] == line_num]
            start_index = f"{line_num}.0"
            
            for token_value, token_type, _ in line_tokens:
                color = TOKEN_COLORS.get(token_type, 'black')
                pos = self.code_input.search(re.escape(token_value), start_index, tk.END, regexp=True)
                if pos:
                    end_index = f"{pos}+{len(token_value)}c"
                    self.code_input.tag_add(token_type, pos, end_index)
                    self.code_input.tag_config(token_type, foreground=color)
                    start_index = end_index


    def load_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("C Source Files", "*.c"), ("All Files", "*.*")],
            title="Open C File"
        )
        if file_path:
            try:
                with open(file_path, 'r') as f:
                    code = f.read()
                self.code_input.delete("1.0", tk.END)
                self.code_input.insert(tk.END, code)
                self.analyze_code()  # Automatically analyze after loading
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load file:\n{e}")
    
    def show_tokens(self):
        self.tokens_text.delete(1.0, tk.END)
        if not self.analyzer.tokens:
            messagebox.showwarning("Warning", "No tokens found. Please analyze the code first.")
            return
        
        # Organize tokens by line
        tokens_by_line = defaultdict(list)
        for token, token_type, line_num in self.analyzer.tokens:
            tokens_by_line[line_num].append((token, token_type))
        
        # Display tokens
        for line_num in sorted(tokens_by_line.keys()):
            self.tokens_text.insert(tk.END, f"Line {line_num}:\n")
            for token, token_type in tokens_by_line[line_num]:
                self.tokens_text.insert(tk.END, f"  {token:20} {token_type}\n")
            self.tokens_text.insert(tk.END, "\n")
    
    def show_symbol_table(self):
        # Clear existing data
        for item in self.symbol_tree.get_children():
            self.symbol_tree.delete(item)
        
        if not self.analyzer.symbol_table:
            messagebox.showwarning("Warning", "No symbols found in the symbol table.")
            return
        
        for entry in self.analyzer.symbol_table:
            usage_lines = ", ".join(map(str, entry['usage_lines'])) if entry['usage_lines'] else "None"
            self.symbol_tree.insert('', tk.END, values=(
                entry['name'],
                entry['type'],
                entry['size'],
                entry['dimension'],
                entry['declaration_line'],
                usage_lines,
                hex(entry['address'])  # Convert to hex here for display only
            ))
    
    def export_tokens(self):
        if not self.analyzer.tokens:
            messagebox.showwarning("Warning", "No tokens to export.")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            title="Save Tokens As"
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    # Organize tokens by line
                    tokens_by_line = defaultdict(list)
                    for token, token_type, line_num in self.analyzer.tokens:
                        tokens_by_line[line_num].append((token, token_type))
                    
                    # Write tokens to file
                    for line_num in sorted(tokens_by_line.keys()):
                        f.write(f"Line {line_num}:\n")
                        for token, token_type in tokens_by_line[line_num]:
                            f.write(f"  {token:20} {token_type}\n")
                        f.write("\n")
                
                messagebox.showinfo("Success", f"Tokens exported to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export tokens: {str(e)}")
    
    def export_symbol_table(self):
        if not self.analyzer.symbol_table:
            messagebox.showwarning("Warning", "No symbol table to export.")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            title="Save Symbol Table As"
        )
        
        if file_path:
            try:
                with open(file_path, 'w') as f:
                    # Write header
                    f.write(f"{'Name':<15} {'Type':<10} {'Size':<6} {'Dimension':<10} {'Declaration':<12} {'Usage':<20} {'Address':<10}\n")
                    f.write("-" * 85 + "\n")
                    
                    # Write each entry
                    for entry in self.analyzer.symbol_table:
                        usage_lines = ", ".join(map(str, entry['usage_lines'])) if entry['usage_lines'] else "None"
                        f.write(
                            f"{entry['name']:<15} "
                            f"{entry['type']:<10} "
                            f"{entry['size']:<6} "
                            f"{entry['dimension']:<10} "
                            f"{entry['declaration_line']:<12} "
                            f"{usage_lines:<20} "
                            f"{hex(entry['address']):<10}\n"
                        )
                
                messagebox.showinfo("Success", f"Symbol table exported to {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export symbol table: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    try:
        import ttkthemes
        style = ttkthemes.ThemedStyle(root)
        style.set_theme("arc")
    except ImportError:
        # Fallback to default theme if ttkthemes is not available
        pass
    
    app = LexicalAnalyzerApp(root)
    root.mainloop()