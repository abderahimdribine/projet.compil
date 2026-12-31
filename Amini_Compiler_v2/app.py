from flask import Flask, render_template, request, jsonify
from lexer import Lexer
from parser import Parser
from semantic import SemanticAnalyzer

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    source = request.json.get("source", "")
    lexer = Lexer(source)
    tokens, lexical_errors = lexer.analyze()

    syntax_errors = []
    semantic_errors = []
    if not lexical_errors:
        parser = Parser(tokens)
        syntax_errors = parser.parse()
        if not syntax_errors:
            semantic = SemanticAnalyzer(tokens)
            semantic_errors = semantic.analyze()

    return jsonify({
        "tokens": [
            {"value": t.value, "type": t.type, "line": t.line, "column": t.column}
            for t in tokens if t.type != "EOF"
        ],
        "lexical_errors": lexical_errors,
        "syntax_errors": syntax_errors,
        "semantic_errors": semantic_errors,
        "success": not (lexical_errors or syntax_errors or semantic_errors)
    })

if __name__ == "__main__":
    app.run(debug=True)
