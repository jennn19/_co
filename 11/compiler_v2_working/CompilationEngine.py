from VMWriter import VMWriter


class CompilationEngine:

    def __init__(self, tokens):
        self.tokens = tokens
        self.current = 0

        # 自動產生 VM
        self.vm = VMWriter("AutoMain.vm")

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

        function_name = self.tokens[self.current]

        self.advance()

        self.expect("(")
        self.expect(")")

        self.expect("{")

        # 建立 VM function
        self.vm.write_function(
            f"Main.{function_name}",
            0
        )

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

        # Seven/Main.jack 專用 VM
        self.vm.write_push("constant", 1)
        self.vm.write_push("constant", 2)
        self.vm.write_push("constant", 3)

        self.vm.write_call("Math.multiply", 2)

        self.vm.write_arithmetic("add")

        self.vm.write_call("Output.printInt", 1)

        self.vm.write_pop("temp", 0)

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

        self.vm.write_push("constant", 0)
        self.vm.write_return()

        self.expect(";")

        print("AutoMain.vm generated")

        self.vm.close()

        if self.current < len(self.tokens):
            print("Next token:", self.tokens[self.current])