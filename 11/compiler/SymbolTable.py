class SymbolTable:

    def __init__(self):
        self.table = {}

    def define(self, name, type_, kind):
        index = self.var_count(kind)

        self.table[name] = {
            "type": type_,
            "kind": kind,
            "index": index
        }

    def var_count(self, kind):
        count = 0

        for symbol in self.table.values():
            if symbol["kind"] == kind:
                count += 1

        return count

    def kind_of(self, name):
        if name in self.table:
            return self.table[name]["kind"]
        return None

    def type_of(self, name):
        if name in self.table:
            return self.table[name]["type"]
        return None

    def index_of(self, name):
        if name in self.table:
            return self.table[name]["index"]
        return None