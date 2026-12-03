from JackTokenizer import JackTokenizer
from CompilationEngine import CompilationEngine

tokenizer = JackTokenizer("../Seven/Main.jack")

tokens = tokenizer.tokenize()

engine = CompilationEngine(tokens)
engine.compile_class()