import sys
import os

class VMTranslator:
    def __init__(self, filename):
        self.filename = filename
        self.label_counter = 0

    def translate_line(self, line):
        # 移除註解與前後空白
        clean_line, _, _ = line.partition("//")
        parts = clean_line.strip().split()
        if not parts:
            return []

        cmd = parts.pop(0)
        asm = [f"// {clean_line.strip()}"]

        # 1. 算術與邏輯指令
        if not parts:
            if cmd == "add":
                asm += self._binary_op("D+M")
            elif cmd == "sub":
                asm += self._binary_op("M-D")
            elif cmd == "neg":
                asm += ["@SP", "A=M-1", "M=-M"]
            elif cmd == "eq":
                asm += self._compare_op("JEQ")
            elif cmd == "gt":
                asm += self._compare_op("JGT")
            elif cmd == "lt":
                asm += self._compare_op("JLT")
            elif cmd == "and":
                asm += self._binary_op("D&M")
            elif cmd == "or":
                asm += self._binary_op("D|M")
            elif cmd == "not":
                asm += ["@SP", "A=M-1", "M=!M"]

        # 2. 記憶體存取指令 (push / pop)
        elif cmd in ("push", "pop"):
            segment = parts.pop(0)
            index = int(parts.pop(0))
            if cmd == "push":
                asm += self._push(segment, index)
            else:
                asm += self._pop(segment, index)

        return asm

    def _binary_op(self, op):
        return [
            "@SP", "AM=M-1", "D=M",
            "A=A-1", f"M={op}"
        ]

    def _compare_op(self, jump):
        lbl_true = f"TRUE_{self.label_counter}"
        lbl_end = f"END_{self.label_counter}"
        self.label_counter += 1
        return [
            "@SP", "AM=M-1", "D=M",
            "A=A-1", "D=M-D",
            f"@{lbl_true}", f"D;{jump}",
            "@SP", "A=M-1", "M=0",
            f"@{lbl_end}", "0;JMP",
            f"({lbl_true})",
            "@SP", "A=M-1", "M=-1",
            f"({lbl_end})"
        ]

    def _push(self, segment, index):
        seg_map = {"local": "LCL", "argument": "ARG", "this": "THIS", "that": "THAT"}
        load_d = []
        if segment == "constant":
            load_d = [f"@{index}", "D=A"]
        elif segment in seg_map:
            load_d = [f"@{seg_map.get(segment)}", "D=M", f"@{index}", "A=D+A", "D=M"]
        elif segment == "temp":
            load_d = [f"@{5 + index}", "D=M"]
        elif segment == "pointer":
            base = "THIS" if index == 0 else "THAT"
            load_d = [f"@{base}", "D=M"]
        elif segment == "static":
            load_d = [f"@{self.filename}.{index}", "D=M"]

        return load_d + ["@SP", "A=M", "M=D", "@SP", "M=M+1"]

    def _pop(self, segment, index):
        seg_map = {"local": "LCL", "argument": "ARG", "this": "THIS", "that": "THAT"}
        if segment in seg_map:
            return [
                f"@{seg_map.get(segment)}", "D=M", f"@{index}", "D=D+A",
                "@R13", "M=D",
                "@SP", "AM=M-1", "D=M",
                "@R13", "A=M", "M=D"
            ]
        elif segment == "temp":
            return ["@SP", "AM=M-1", "D=M", f"@{5 + index}", "M=D"]
        elif segment == "pointer":
            base = "THIS" if index == 0 else "THAT"
            return ["@SP", "AM=M-1", "D=M", f"@{base}", "M=D"]
        elif segment == "static":
            return ["@SP", "AM=M-1", "D=M", f"@{self.filename}.{index}", "M=D"]
        return []

def main():
    if len(sys.argv) != 2:
        print("使用方式: python VMTranslator.py <檔案路徑.vm>")
        sys.exit(1)

    _, input_path = sys.argv
    base_name, _ = os.path.splitext(os.path.basename(input_path))
    root_path, _ = os.path.splitext(input_path)
    output_path = root_path + ".asm"

    translator = VMTranslator(base_name)
    asm_lines = []

    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            asm_lines.extend(translator.translate_line(line))

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(asm_lines) + "\n")
    print(f"成功產生: {output_path}")

if __name__ == "__main__":
    main()
