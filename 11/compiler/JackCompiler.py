import os
import re
import sys

# ==========================================
# 1. JackTokenizer: 詞法分析器
# ==========================================
class JackTokenizer:
    KEYWORDS = {
        'class', 'constructor', 'function', 'method', 'field', 'static',
        'var', 'int', 'char', 'boolean', 'void', 'true', 'false', 'null',
        'this', 'let', 'do', 'if', 'else', 'while', 'return'
    }
    SYMBOLS = {
        '{', '}', '(', ')', '[', ']', '.', ',', ';', '+', '-', '*', '/',
        '&', '|', '<', '>', '=', '~'
    }

    def __init__(self, input_file):
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()
        content = self._remove_comments(content)
        self.tokens = self._tokenize(content)
        self.current_idx = -1
        self.current_token = None
        self.token_type = None

    def _remove_comments(self, text):
        pattern = r'/\*[\s\S]*?\*/|//.*'
        return re.sub(pattern, '', text)

    def _tokenize(self, text):
        token_pattern = r'"[^"\n]*"|[{}()\[\].,;+\-*/&|<>=~]|[a-zA-Z_]\w*|\d+'
        return re.findall(token_pattern, text)

    def has_more_tokens(self):
        return self.current_idx + 1 < len(self.tokens)

    def advance(self):
        if self.has_more_tokens():
            self.current_idx += 1
            self.current_token = self.tokens[self.current_idx]
            self._determine_type()

    def _determine_type(self):
        t = self.current_token
        if t in self.KEYWORDS:
            self.token_type = 'KEYWORD'
        elif t in self.SYMBOLS:
            self.token_type = 'SYMBOL'
        elif t.isdigit():
            self.token_type = 'INT_CONST'
        elif t.startswith('"') and t.endswith('"'):
            self.token_type = 'STRING_CONST'
        else:
            self.token_type = 'IDENTIFIER'

    def key_word(self):
        return self.current_token

    def symbol(self):
        return self.current_token

    def identifier(self):
        return self.current_token

    def int_val(self):
        return int(self.current_token)

    def string_val(self):
        return self.current_token[1:-1]


# ==========================================
# 2. SymbolTable: 符號表
# ==========================================
class SymbolTable:
    def __init__(self):
        self.class_scope = {}
        self.subroutine_scope = {}
        self.indices = {'STATIC': 0, 'FIELD': 0, 'ARG': 0, 'VAR': 0}

    def start_subroutine(self):
        self.subroutine_scope.clear()
        self.indices['ARG'] = 0
        self.indices['VAR'] = 0

    def define(self, name, var_type, kind):
        kind = kind.upper()
        idx = self.indices[kind]
        self.indices[kind] += 1
        if kind in ('STATIC', 'FIELD'):
            self.class_scope[name] = (var_type, kind, idx)
        else:
            self.subroutine_scope[name] = (var_type, kind, idx)

    def var_count(self, kind):
        return self.indices[kind.upper()]

    def kind_of(self, name):
        if name in self.subroutine_scope:
            return self.subroutine_scope[name][1]
        if name in self.class_scope:
            return self.class_scope[name][1]
        return 'NONE'

    def type_of(self, name):
        if name in self.subroutine_scope:
            return self.subroutine_scope[name][0]
        if name in self.class_scope:
            return self.class_scope[name][0]
        return None

    def index_of(self, name):
        if name in self.subroutine_scope:
            return self.subroutine_scope[name][2]
        if name in self.class_scope:
            return self.class_scope[name][2]
        return None


# ==========================================
# 3. VMWriter: VM 程式碼產生器
# ==========================================
class VMWriter:
    KIND_TO_SEG = {
        'STATIC': 'static',
        'FIELD': 'this',
        'ARG': 'argument',
        'VAR': 'local'
    }

    def __init__(self, output_file):
        self.f = open(output_file, 'w', encoding='utf-8')

    def write_push(self, segment, index):
        seg = self.KIND_TO_SEG.get(segment.upper(), segment.lower())
        self.f.write(f"push {seg} {index}\n")

    def write_pop(self, segment, index):
        seg = self.KIND_TO_SEG.get(segment.upper(), segment.lower())
        self.f.write(f"pop {seg} {index}\n")

    def write_arithmetic(self, command):
        self.f.write(f"{command.lower()}\n")

    def write_label(self, label):
        self.f.write(f"label {label}\n")

    def write_goto(self, label):
        self.f.write(f"goto {label}\n")

    def write_if(self, label):
        self.f.write(f"if-goto {label}\n")

    def write_call(self, name, n_args):
        self.f.write(f"call {name} {n_args}\n")

    def write_function(self, name, n_locals):
        self.f.write(f"function {name} {n_locals}\n")

    def write_return(self):
        self.f.write("return\n")

    def close(self):
        self.f.close()


# ==========================================
# 4. CompilationEngine: 語法與語意編譯引擎
# ==========================================
class CompilationEngine:
    OP_MAP = {
        '+': 'add', '-': 'sub', '&': 'and', '|': 'or',
        '<': 'lt', '>': 'gt', '=': 'eq'
    }
    UNARY_OP_MAP = {'-': 'neg', '~': 'not'}

    def __init__(self, tokenizer, vm_writer):
        self.tk = tokenizer
        self.vm = vm_writer
        self.st = SymbolTable()
        self.class_name = ""
        self.label_counter = 0

        if self.tk.has_more_tokens():
            self.tk.advance()
            self.compile_class()

    def _new_label(self, prefix):
        label = f"{prefix}_{self.label_counter}"
        self.label_counter += 1
        return label

    def _eat(self, expected=None):
        val = self.tk.current_token
        if expected and val != expected:
            raise SyntaxError(f"Expected '{expected}', got '{val}'")
        if self.tk.has_more_tokens():
            self.tk.advance()
        return val

    def compile_class(self):
        self._eat('class')
        self.class_name = self._eat()
        self._eat('{')

        while self.tk.current_token in ('static', 'field'):
            self.compile_class_var_dec()

        while self.tk.current_token in ('constructor', 'function', 'method'):
            self.compile_subroutine()

        self._eat('}')

    def compile_class_var_dec(self):
        kind = self._eat()
        var_type = self._eat()
        name = self._eat()
        self.st.define(name, var_type, kind)

        while self.tk.current_token == ',':
            self._eat(',')
            name = self._eat()
            self.st.define(name, var_type, kind)

        self._eat(';')

    def compile_subroutine(self):
        self.st.start_subroutine()
        sub_kind = self._eat()
        self._eat()
        sub_name = self._eat()

        if sub_kind == 'method':
            self.st.define('this', self.class_name, 'ARG')

        self._eat('(')
        self.compile_parameter_list()
        self._eat(')')

        self._eat('{')
        while self.tk.current_token == 'var':
            self.compile_var_dec()

        n_locals = self.st.var_count('VAR')
        self.vm.write_function(f"{self.class_name}.{sub_name}", n_locals)

        if sub_kind == 'constructor':
            n_fields = self.st.var_count('FIELD')
            self.vm.write_push('constant', n_fields)
            self.vm.write_call('Memory.alloc', 1)
            self.vm.write_pop('pointer', 0)
        elif sub_kind == 'method':
            self.vm.write_push('argument', 0)
            self.vm.write_pop('pointer', 0)

        self.compile_statements()
        self._eat('}')

    def compile_parameter_list(self):
        if self.tk.current_token != ')':
            var_type = self._eat()
            name = self._eat()
            self.st.define(name, var_type, 'ARG')

            while self.tk.current_token == ',':
                self._eat(',')
                var_type = self._eat()
                name = self._eat()
                self.st.define(name, var_type, 'ARG')

    def compile_var_dec(self):
        self._eat('var')
        var_type = self._eat()
        name = self._eat()
        self.st.define(name, var_type, 'VAR')

        while self.tk.current_token == ',':
            self._eat(',')
            name = self._eat()
            self.st.define(name, var_type, 'VAR')

        self._eat(';')

    def compile_statements(self):
        while self.tk.current_token in ('let', 'if', 'while', 'do', 'return'):
            stmt = self.tk.current_token
            if stmt == 'let':
                self.compile_let()
            elif stmt == 'if':
                self.compile_if()
            elif stmt == 'while':
                self.compile_while()
            elif stmt == 'do':
                self.compile_do()
            elif stmt == 'return':
                self.compile_return()

    def compile_let(self):
        self._eat('let')
        var_name = self._eat()
        kind = self.st.kind_of(var_name)
        idx = self.st.index_of(var_name)

        is_array = False
        if self.tk.current_token == '[':
            is_array = True
            self.vm.write_push(kind, idx)
            self._eat('[')
            self.compile_expression()
            self._eat(']')
            self.vm.write_arithmetic('add')

        self._eat('=')
        self.compile_expression()
        self._eat(';')

        if is_array:
            self.vm.write_pop('temp', 0)
            self.vm.write_pop('pointer', 1)
            self.vm.write_push('temp', 0)
            self.vm.write_pop('that', 0)
        else:
            self.vm.write_pop(kind, idx)

    def compile_if(self):
        else_label = self._new_label("IF_ELSE")
        end_label = self._new_label("IF_END")

        self._eat('if')
        self._eat('(')
        self.compile_expression()
        self._eat(')')

        self.vm.write_arithmetic('not')
        self.vm.write_if(else_label)

        self._eat('{')
        self.compile_statements()
        self._eat('}')

