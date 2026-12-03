import os
import re
import sys

# ==========================================
# 1. JackTokenizer
# ==========================================
class JackTokenizer:
    KEYWORDS = {
        'class', 'constructor', 'function', 'method', 'field', 'static',
        'var', 'int', 'char', 'boolean', 'void', 'true', 'false', 'null',
        'this', 'let', 'do', 'if', 'else', 'while', 'return'
    }
    SYMBOLS = set('{}()[].,;+-*/&|<>=~')

    def __init__(self, input_file):
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()
        content = self._remove_comments(content)
        self.tokens = self._tokenize(content)
        self.current_idx = -1
        self.current_token = None
        self.token_type = None

    def _remove_comments(self, text):
        return re.sub(r'/\*[\s\S]*?\*/|//.*', '', text)

    def _tokenize(self, text):
        token_pattern = r'"[^"\n]*"|[{}()\[\].,;+\-*/&|<>=~]|[A-Za-z_]\w*|\d+'
        return re.findall(token_pattern, text)

    def has_more_tokens(self):
        return self.current_idx + 1 < len(self.tokens)

    def advance(self):
        if self.has_more_tokens():
            self.current_idx += 1
            self.current_token = self.tokens[self.current_idx]
            self._determine_type()

    def peek(self):
        if self.has_more_tokens():
            return self.tokens[self.current_idx + 1]
        return None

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
# 2. SymbolTable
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
# 3. VMWriter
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
# 4. CompilationEngine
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
        self.class_name = ''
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
        if expected is not None and val != expected:
            raise SyntaxError(f"Expected '{expected}', got '{val}' at token {self.tk.current_idx}")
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
        kind = self._eat()  # static/field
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
        sub_kind = self._eat()  # constructor/function/method
        self._eat()  # return type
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
        else_label = self._new_label('IF_FALSE')
        end_label = self._new_label('IF_END')
        self._eat('if')
        self._eat('(')
        self.compile_expression()
        self._eat(')')
        self.vm.write_arithmetic('not')
        self.vm.write_if(else_label)
        self._eat('{')
        self.compile_statements()
        self._eat('}')
        if self.tk.current_token == 'else':
            self.vm.write_goto(end_label)
            self.vm.write_label(else_label)
            self._eat('else')
            self._eat('{')
            self.compile_statements()
            self._eat('}')
            self.vm.write_label(end_label)
        else:
            self.vm.write_label(else_label)

    def compile_while(self):
        start_label = self._new_label('WHILE_EXP')
        end_label = self._new_label('WHILE_END')
        self.vm.write_label(start_label)
        self._eat('while')
        self._eat('(')
        self.compile_expression()
        self._eat(')')
        self.vm.write_arithmetic('not')
        self.vm.write_if(end_label)
        self._eat('{')
        self.compile_statements()
        self._eat('}')
        self.vm.write_goto(start_label)
        self.vm.write_label(end_label)

    def compile_do(self):
        self._eat('do')
        self._compile_subroutine_call()
        self._eat(';')
        self.vm.write_pop('temp', 0)

    def compile_return(self):
        self._eat('return')
        if self.tk.current_token != ';':
            self.compile_expression()
        else:
            self.vm.write_push('constant', 0)
        self._eat(';')
        self.vm.write_return()

    def compile_expression(self):
        self.compile_term()
        while self.tk.current_token in self.OP_MAP or self.tk.current_token in ('*', '/'):
            op = self._eat()
            self.compile_term()
            if op in self.OP_MAP:
                self.vm.write_arithmetic(self.OP_MAP[op])
            elif op == '*':
                self.vm.write_call('Math.multiply', 2)
            elif op == '/':
                self.vm.write_call('Math.divide', 2)

    def compile_term(self):
        tt = self.tk.token_type
        tok = self.tk.current_token
        if tt == 'INT_CONST':
            self.vm.write_push('constant', self.tk.int_val())
            self._eat()
        elif tt == 'STRING_CONST':
            s = self.tk.string_val()
            self.vm.write_push('constant', len(s))
            self.vm.write_call('String.new', 1)
            for ch in s:
                self.vm.write_push('constant', ord(ch))
                self.vm.write_call('String.appendChar', 2)
            self._eat()
        elif tt == 'KEYWORD':
            if tok == 'true':
                self.vm.write_push('constant', 0)
                self.vm.write_arithmetic('not')
            elif tok in ('false', 'null'):
                self.vm.write_push('constant', 0)
            elif tok == 'this':
                self.vm.write_push('pointer', 0)
            else:
                raise SyntaxError(f"Unexpected keyword in term: {tok}")
            self._eat()
        elif tok == '(':
            self._eat('(')
            self.compile_expression()
            self._eat(')')
        elif tok in self.UNARY_OP_MAP:
            op = self._eat()
            self.compile_term()
            self.vm.write_arithmetic(self.UNARY_OP_MAP[op])
        elif tt == 'IDENTIFIER':
            name = self._eat()
            if self.tk.current_token == '[':
                kind = self.st.kind_of(name)
                idx = self.st.index_of(name)
                self.vm.write_push(kind, idx)
                self._eat('[')
                self.compile_expression()
                self._eat(']')
                self.vm.write_arithmetic('add')
                self.vm.write_pop('pointer', 1)
                self.vm.write_push('that', 0)
            elif self.tk.current_token in ('(', '.'):
                self._compile_subroutine_call_with_name(name)
            else:
                kind = self.st.kind_of(name)
                idx = self.st.index_of(name)
                self.vm.write_push(kind, idx)
        else:
            raise SyntaxError(f"Unexpected term: {tok}")

    def _compile_subroutine_call(self):
        name = self._eat()
        self._compile_subroutine_call_with_name(name)

    def _compile_subroutine_call_with_name(self, name):
        n_args = 0
        if self.tk.current_token == '.':
            self._eat('.')
            sub_name = self._eat()
            kind = self.st.kind_of(name)
            if kind != 'NONE':
                # method call on object variable
                idx = self.st.index_of(name)
                obj_type = self.st.type_of(name)
                self.vm.write_push(kind, idx)
                n_args += 1
                full_name = f"{obj_type}.{sub_name}"
            else:
                full_name = f"{name}.{sub_name}"
        else:
            # method call on this
            self.vm.write_push('pointer', 0)
            n_args += 1
            full_name = f"{self.class_name}.{name}"
        self._eat('(')
        n_args += self.compile_expression_list()
        self._eat(')')
        self.vm.write_call(full_name, n_args)

    def compile_expression_list(self):
        n_args = 0
        if self.tk.current_token != ')':
            self.compile_expression()
            n_args = 1
            while self.tk.current_token == ',':
                self._eat(',')
                self.compile_expression()
                n_args += 1
        return n_args


# ==========================================
# 5. JackCompiler
# ==========================================
def compile_file(jack_file):
    out_file = os.path.splitext(jack_file)[0] + '.vm'
    tokenizer = JackTokenizer(jack_file)
    vm_writer = VMWriter(out_file)
    CompilationEngine(tokenizer, vm_writer)
    vm_writer.close()
    print(f"Compiled: {jack_file} -> {out_file}")


def main():
    if len(sys.argv) != 2:
        print("Usage: python JackCompiler.py <file.jack|directory>")
        sys.exit(1)
    target = sys.argv[1]
    if os.path.isdir(target):
        for name in sorted(os.listdir(target)):
            if name.endswith('.jack'):
                compile_file(os.path.join(target, name))
    elif target.endswith('.jack'):
        compile_file(target)
    else:
        print("Provide a .jack file or directory")
        sys.exit(1)


if __name__ == '__main__':
    main()

