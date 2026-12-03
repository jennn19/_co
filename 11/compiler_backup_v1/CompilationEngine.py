class CompilationEngine:

    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

    def advance(self):
        self.current += 1

    def expect(self, token):
        if self.current >= len(self.tokens):
            print(f"Syntax Error: expected {token}, but reached EOF")
            return

        if self.tokens[self.current] == token:
            print(f"Found {token}")
            self.advance()
        else:
            print(
                f"Syntax Error: expected {token}, got {self.tokens[self.current]}"
            )

    def compile_class(self):
        self.expect("class")

        class_name = self.tokens[self.current]
        print("Class name:", class_name)
        self.advance()

        self.expect("{")

        print("Next token:", self.tokens[self.current])

        self.compile_subroutine()

    def compile_subroutine(self):
        print("Subroutine type:", self.tokens[self.current])
        self.advance()

        print("Return type:", self.tokens[self.current])
        self.advance()

        print("Function name:", self.tokens[self.current])
        self.advance()

        self.expect("(")
        self.expect(")")

        self.expect("{")

        print("Next token:", self.tokens[self.current])

        self.compile_do()

    def compile_do(self):
        self.expect("do")

        print("Object:", self.tokens[self.current])
        self.advance()

        self.expect(".")

        print("Method:", self.tokens[self.current])
        self.advance()

        self.expect("(")

        self.compile_expression()

        self.expect(")")
        self.expect(";")

        print("Next token:", self.tokens[self.current])

        self.compile_return()

    def compile_expression(self):
        level = 1

        print("Expression starts with:", self.tokens[self.current])

        while level > 0:

            token = self.tokens[self.current]

            print("Expr token:", token)

            if token == "(":
                level += 1

            elif token == ")":
                level -= 1

                if level == 0:
                    break

            self.advance()

    def compile_return(self):
        self.expect("return")

        print("Return statement found")

        self.expect(";")

        print("Next token:", self.tokens[self.current])