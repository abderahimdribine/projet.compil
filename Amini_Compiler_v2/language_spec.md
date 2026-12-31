# Amini Language — Initial Specification

## 1. General structure
```text
program ProgramName {
    statements
}
```

## 2. Data types
- `int`: integer values
- `float`: decimal values
- `bool`: `true` or `false`
- `string`: text between double quotes

## 3. Instructions
```text
int age = 20;
float price = 12.5;
bool ready = true;
string name = "Ali";
age = age + 1;
print(age);
input(age);
```

## 4. Control structures
```text
if (age >= 18) {
    print("Adult");
} else {
    print("Minor");
}

while (age < 25) {
    age = age + 1;
}
```

## 5. Operators
- Arithmetic: `+ - * /`
- Comparison: `== != < <= > >=`
- Logical: `&& || !`
- Assignment: `=`

## 6. Comments
Single-line comments start with `//`.

## 7. Grammar (EBNF — initial)
```text
program       = "program", identifier, "{", { statement }, "}" ;
statement     = declaration | assignment | print | input | if_stmt | while_stmt ;
declaration   = type, identifier, [ "=", expression ], ";" ;
assignment    = identifier, "=", expression, ";" ;
print         = "print", "(", expression, ")", ";" ;
input         = "input", "(", identifier, ")", ";" ;
if_stmt       = "if", "(", expression, ")", block, [ "else", block ] ;
while_stmt    = "while", "(", expression, ")", block ;
block         = "{", { statement }, "}" ;
type          = "int" | "float" | "bool" | "string" ;
expression    = logical_or ;
```

Expression precedence, from lowest to highest:
`||`, `&&`, `== !=`, `< <= > >=`, `+ -`, `* /`, unary `! -`, primary.

Primary expressions include identifiers, integer/float/string/boolean literals, and parenthesized expressions.
