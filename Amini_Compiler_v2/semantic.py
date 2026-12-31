class SemanticAnalyzer:
    """Basic semantic checks: declarations, assignments, and expression types."""
    TYPE_TOKENS = {
        "TYPE_INT": "int", "TYPE_FLOAT": "float",
        "TYPE_BOOL": "bool", "TYPE_STRING": "string"
    }

    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.symbols = {}
        self.errors = []

    def current(self):
        return self.tokens[self.pos]

    def advance(self):
        t = self.current()
        if t.type != "EOF":
            self.pos += 1
        return t

    def match(self, *types):
        if self.current().type in types:
            return self.advance()
        return None

    def expect(self, typ):
        if self.current().type == typ:
            return self.advance()
        raise ValueError("Unexpected token")

    def error(self, token, message):
        self.errors.append(f"Semantic error at line {token.line}, column {token.column}: {message}")

    def analyze(self):
        try:
            self.expect("PROGRAM")
            self.advance()  # program name
            self.expect("LBRACE")
            while self.current().type not in ("RBRACE", "EOF"):
                self.statement()
        except (ValueError, IndexError):
            pass
        return self.errors

    def statement(self):
        if self.current().type in self.TYPE_TOKENS:
            self.declaration()
        elif self.current().type == "IDENTIFIER":
            self.assignment()
        elif self.current().type == "PRINT":
            self.skip_call()
        elif self.current().type == "INPUT":
            self.input_stmt()
        elif self.current().type == "IF":
            self.condition_stmt("IF")
        elif self.current().type == "WHILE":
            self.condition_stmt("WHILE")
        else:
            self.advance()

    def declaration(self):
        type_token = self.advance()
        var = self.advance()
        name = var.value
        if name in self.symbols:
            self.error(var, f"variable '{name}' is already declared")
        declared_type = self.TYPE_TOKENS[type_token.type]
        self.symbols[name] = declared_type
        if self.match("ASSIGN"):
            expr_type = self.expression()
            if not self.compatible(declared_type, expr_type):
                self.error(var, f"cannot assign {expr_type} to {declared_type} variable '{name}'")
        self.match("SEMICOLON")

    def assignment(self):
        var = self.advance()
        name = var.value
        self.expect("ASSIGN")
        expr_type = self.expression()
        if name not in self.symbols:
            self.error(var, f"variable '{name}' is not declared")
        elif not self.compatible(self.symbols[name], expr_type):
            self.error(var, f"cannot assign {expr_type} to {self.symbols[name]} variable '{name}'")
        self.match("SEMICOLON")

    def input_stmt(self):
        self.advance()
        self.match("LPAREN")
        var = self.advance()
        if var.type == "IDENTIFIER" and var.value not in self.symbols:
            self.error(var, f"variable '{var.value}' is not declared")
        while self.current().type not in ("RPAREN", "EOF"):
            self.advance()
        self.match("RPAREN")
        self.match("SEMICOLON")

    def skip_call(self):
        self.advance()
        depth = 0
        while self.current().type != "EOF":
            t = self.advance()
            if t.type == "LPAREN":
                depth += 1
            elif t.type == "RPAREN":
                depth -= 1
                if depth == 0:
                    break
        self.match("SEMICOLON")

    def condition_stmt(self, kind):
        self.advance()
        self.match("LPAREN")
        self.expression()
        while self.current().type not in ("RPAREN", "EOF"):
            self.advance()
        self.match("RPAREN")
        self.skip_block()
        if kind == "IF" and self.match("ELSE"):
            self.skip_block()

    def skip_block(self):
        if not self.match("LBRACE"):
            return
        depth = 1
        while depth and self.current().type != "EOF":
            if self.current().type == "LBRACE":
                depth += 1
            elif self.current().type == "RBRACE":
                depth -= 1
            self.advance()

    def expression(self):
        # Type-aware scan of a simple expression. Identifiers are checked.
        types = []
        while self.current().type not in (
            "SEMICOLON", "RPAREN", "COMMA", "RBRACE", "EOF",
            "ELSE"
        ):
            t = self.current()
            if t.type == "IDENTIFIER":
                if t.value not in self.symbols:
                    self.error(t, f"variable '{t.value}' is not declared")
                    types.append("unknown")
                else:
                    types.append(self.symbols[t.value])
            elif t.type == "INT":
                types.append("int")
            elif t.type == "FLOAT":
                types.append("float")
            elif t.type == "STRING":
                types.append("string")
            elif t.type == "BOOL":
                types.append("bool")
            self.advance()
        if not types:
            return "unknown"
        if "string" in types:
            return "string"
        if "bool" in types:
            return "bool"
        if "float" in types:
            return "float"
        return types[0]

    @staticmethod
    def compatible(target, source):
        return target == source or (target == "float" and source == "int")
