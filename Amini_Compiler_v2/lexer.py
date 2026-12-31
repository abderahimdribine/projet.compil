import re
from dataclasses import dataclass

@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int

class Lexer:
    KEYWORDS = {
        "program": "PROGRAM", "int": "TYPE_INT", "float": "TYPE_FLOAT",
        "bool": "TYPE_BOOL", "string": "TYPE_STRING", "true": "BOOL",
        "false": "BOOL", "if": "IF", "else": "ELSE", "while": "WHILE",
        "print": "PRINT", "input": "INPUT"
    }
    TWO_CHAR = {"==", "!=", "<=", ">=", "&&", "||"}
    ONE_CHAR = {
        "+": "PLUS", "-": "MINUS", "*": "STAR", "/": "SLASH",
        "=": "ASSIGN", "<": "LT", ">": "GT", "!": "NOT",
        "(": "LPAREN", ")": "RPAREN", "{": "LBRACE", "}": "RBRACE",
        ";": "SEMICOLON", ",": "COMMA"
    }

    def __init__(self, source):
        self.source = source
        self.i = 0
        self.line = 1
        self.column = 1
        self.tokens = []
        self.errors = []

    def advance(self):
        ch = self.source[self.i]
        self.i += 1
        if ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def analyze(self):
        while self.i < len(self.source):
            ch = self.source[self.i]
            if ch in " \t\r":
                self.advance()
                continue
            if ch == "\n":
                self.advance()
                continue

            line, col = self.line, self.column

            if ch == "/" and self.i + 1 < len(self.source) and self.source[self.i + 1] == "/":
                while self.i < len(self.source) and self.source[self.i] != "\n":
                    self.advance()
                continue

            if ch == '"':
                self.advance()
                value = ""
                while self.i < len(self.source) and self.source[self.i] != '"':
                    if self.source[self.i] == "\n":
                        self.errors.append(f"Lexical error at line {line}, column {col}: string not closed")
                        break
                    value += self.advance()
                if self.i < len(self.source) and self.source[self.i] == '"':
                    self.advance()
                    self.tokens.append(Token("STRING", value, line, col))
                else:
                    if not any(f"line {line}, column {col}" in e for e in self.errors):
                        self.errors.append(f"Lexical error at line {line}, column {col}: string not closed")
                continue

            if ch.isalpha() or ch == "_":
                value = ""
                while self.i < len(self.source) and (self.source[self.i].isalnum() or self.source[self.i] == "_"):
                    value += self.advance()
                kind = self.KEYWORDS.get(value, "IDENTIFIER")
                self.tokens.append(Token(kind, value, line, col))
                continue

            if ch.isdigit():
                value = ""
                while self.i < len(self.source) and self.source[self.i].isdigit():
                    value += self.advance()
                kind = "INT"
                if self.i < len(self.source) and self.source[self.i] == ".":
                    if self.i + 1 < len(self.source) and self.source[self.i + 1].isdigit():
                        value += self.advance()
                        while self.i < len(self.source) and self.source[self.i].isdigit():
                            value += self.advance()
                        kind = "FLOAT"
                self.tokens.append(Token(kind, value, line, col))
                continue

            pair = self.source[self.i:self.i + 2]
            if pair in self.TWO_CHAR:
                self.advance()
                self.advance()
                self.tokens.append(Token({
                    "==": "EQ", "!=": "NE", "<=": "LE", ">=": "GE",
                    "&&": "AND", "||": "OR"
                }[pair], pair, line, col))
                continue

            if ch in self.ONE_CHAR:
                self.advance()
                self.tokens.append(Token(self.ONE_CHAR[ch], ch, line, col))
                continue

            self.errors.append(f"Lexical error at line {line}, column {col}: unknown character '{ch}'")
            self.advance()

        self.tokens.append(Token("EOF", "", self.line, self.column))
        return self.tokens, self.errors
