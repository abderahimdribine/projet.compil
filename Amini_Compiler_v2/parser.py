class Parser:
    """Recursive-descent parser for the Amini language."""
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = []

    def current(self):
        return self.tokens[self.pos]

    def check(self, *types):
        return self.current().type in types

    def advance(self):
        token = self.current()
        if token.type != "EOF":
            self.pos += 1
        return token

    def match(self, *types):
        if self.check(*types):
            return self.advance()
        return None

    def expect(self, typ, message=None):
        if self.check(typ):
            return self.advance()
        t = self.current()
        self.errors.append(f"Syntax error at line {t.line}, column {t.column}: {message or ('expected ' + typ + ', found ' + t.type)}")
        raise ParseError()

    def parse(self):
        try:
            self.expect("PROGRAM", "program must start with 'program'")
            self.expect("IDENTIFIER", "expected program name")
            self.expect("LBRACE", "expected '{' after program name")
            while not self.check("RBRACE", "EOF"):
                old = self.pos
                self.statement()
                if self.pos == old:
                    self.advance()
            self.expect("RBRACE", "expected '}' at end of program")
            self.expect("EOF")
        except ParseError:
            pass
        return self.errors

    def statement(self):
        if self.check("TYPE_INT", "TYPE_FLOAT", "TYPE_BOOL", "TYPE_STRING"):
            self.declaration()
        elif self.check("IDENTIFIER"):
            self.assignment()
        elif self.check("PRINT"):
            self.print_stmt()
        elif self.check("INPUT"):
            self.input_stmt()
        elif self.check("IF"):
            self.if_stmt()
        elif self.check("WHILE"):
            self.while_stmt()
        else:
            t = self.current()
            self.errors.append(f"Syntax error at line {t.line}, column {t.column}: unexpected token '{t.value or t.type}'")
            raise ParseError()

    def declaration(self):
        self.advance()
        self.expect("IDENTIFIER", "expected variable name")
        if self.match("ASSIGN"):
            self.expression()
        self.expect("SEMICOLON", "expected ';' after declaration")

    def assignment(self):
        self.expect("IDENTIFIER")
        self.expect("ASSIGN", "expected '=' in assignment")
        self.expression()
        self.expect("SEMICOLON", "expected ';' after assignment")

    def print_stmt(self):
        self.advance()
        self.expect("LPAREN")
        self.expression()
        self.expect("RPAREN")
        self.expect("SEMICOLON")

    def input_stmt(self):
        self.advance()
        self.expect("LPAREN")
        self.expect("IDENTIFIER", "input expects a variable name")
        self.expect("RPAREN")
        self.expect("SEMICOLON")

    def if_stmt(self):
        self.advance()
        self.expect("LPAREN")
        self.expression()
        self.expect("RPAREN")
        self.block()
        if self.match("ELSE"):
            self.block()

    def while_stmt(self):
        self.advance()
        self.expect("LPAREN")
        self.expression()
        self.expect("RPAREN")
        self.block()

    def block(self):
        self.expect("LBRACE")
        while not self.check("RBRACE", "EOF"):
            old = self.pos
            self.statement()
            if old == self.pos:
                self.advance()
        self.expect("RBRACE")

    def expression(self):
        self.logical_or()

    def logical_or(self):
        self.logical_and()
        while self.match("OR"):
            self.logical_and()

    def logical_and(self):
        self.equality()
        while self.match("AND"):
            self.equality()

    def equality(self):
        self.comparison()
        while self.match("EQ", "NE"):
            self.comparison()

    def comparison(self):
        self.term()
        while self.match("LT", "LE", "GT", "GE"):
            self.term()

    def term(self):
        self.factor()
        while self.match("PLUS", "MINUS"):
            self.factor()

    def factor(self):
        self.unary()
        while self.match("STAR", "SLASH"):
            self.unary()

    def unary(self):
        if self.match("NOT", "MINUS"):
            self.unary()
        else:
            self.primary()

    def primary(self):
        if self.match("INT", "FLOAT", "STRING", "BOOL"):
            return
        if self.match("IDENTIFIER"):
            return
        if self.match("LPAREN"):
            self.expression()
            self.expect("RPAREN")
            return
        t = self.current()
        self.errors.append(f"Syntax error at line {t.line}, column {t.column}: expected expression")
        raise ParseError()

class ParseError(Exception):
    pass
