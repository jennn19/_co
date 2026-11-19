import sys
import os
import glob

class VMTranslator:
    def __init__(self):
        self.filename = ""
        self.func_name = ""
        self.label_counter = 0
        self.call_counter = 0

    def set_file(self, filename):
        self.filename = filename

    def get_bootstrap(self):
        # 初始化 SP=256 並呼叫 Sys.init
        asm = [
            "// Bootstrap code",
            "@256", "D=A", "@SP", "M=D"
        ]
        asm.extend(self._call("Sys.init", 0))
        return asm

    def translate_line(self, line):
        clean_line, _, _ = line.partition("//")
        parts = clean_line.strip().split()
        if not parts:
            return []

        cmd = parts.pop(0)
        asm = [f"// {clean_line.strip()}"]

        # 1. 算術與邏輯指令
        if not parts:
            if cmd == "add":
                asm.extend(self._binary_op("D+M"))
            elif cmd == "sub":
                asm.extend(self._binary_op("M-D"))
            elif cmd == "neg":
                asm.extend(["@SP", "A=M-1", "M=-M"])
            elif cmd == "eq":
                asm.extend(self._compare_op("JEQ"))
            elif cmd == "gt":
                asm.extend(self._compare_op("JGT"))
            elif cmd == "lt":
                asm.extend(self._compare_op("JLT"))
            elif cmd == "and":
                asm.extend(self._binary_op("D&M"))
            elif cmd == "or":
                asm.extend(self._binary_op("D|M"))
            elif cmd == "not":
                asm.extend(["@SP", "A=M-1", "M=!M"])
            elif cmd == "return":
                asm.extend(self._return())

        # 2. 流程控制指令
        elif cmd in ("label", "goto", "if-goto"):
            label = parts.pop(0)
            full_label = f"{self.func_name}${label}" if self.func_name else label
            if cmd == "label":
                asm.append(f"({full_label})")
            elif cmd == "goto":
                asm.extend([f"@{full_label}", "0;JMP"])
            elif cmd == "if-goto":
                asm.extend(["@SP", "AM=M-1", "D=M", f"@{full_label}", "D;JNE"])

        # 3. 記憶體存取與函式指令
        elif cmd in ("push", "pop"):
            segment = parts.pop(0)
            index = int(parts.pop(0))
            if cmd == "push":
                asm.extend(self._push(segment, index))
            else:
                asm.extend(self._pop(segment, index))

        elif cmd == "function":
            f_name = parts.pop(0)
            n_vars = int(parts.pop(0))
            asm.extend(self._function(f_name, n_vars))

        elif cmd == "call":
            f_name = parts.pop(0)
            n_args = int(parts.pop(0))
            asm.extend(self._call(f_name, n_args))

        return asm

    def _binary_op(self, op):
        return ["@SP", "AM=M-1", "D=M", "A=A-1", f"M={op}"]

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
                "@R13", "M=D", "@SP", "AM=M-1", "D=M", "@R13", "A=M", "M=D"
            ]
        elif segment == "temp":
            return ["@SP", "AM=M-1", "D=M", f"@{5 + index}", "M=D"]
        elif segment == "pointer":
            base = "THIS" if index == 0 else "THAT"
            return ["@SP", "AM=M-1", "D=M", f"@{base}", "M=D"]
        elif segment == "static":
            return ["@SP", "AM=M-1", "D=M", f"@{self.filename}.{index}", "M=D"]
        return []

    def _function(self, f_name, n_vars):
        self.func_name = f_name
        asm = [f"({f_name})"]
        for _ in range(n_vars):
            asm.extend(["@SP", "A=M", "M=0", "@SP", "M=M+1"])
        return asm

    def _call(self, f_name, n_args):
        ret_label = f"{f_name}$ret.{self.call_counter}"
        self.call_counter += 1
        asm = [f"@{ret_label}", "D=A", "@SP", "A=M", "M=D", "@SP", "M=M+1"]
        for seg in ("LCL", "ARG", "THIS", "THAT"):
            asm.extend([f"@{seg}", "D=M", "@SP", "A=M", "M=D", "@SP", "M=M+1"])
        asm.extend([
            "@SP", "D=M", "@5", "D=D-A", f"@{n_args}", "D=D-A", "@ARG", "M=D",
            "@SP", "D=M", "@LCL", "M=D",
            f"@{f_name}", "0;JMP",
            f"({ret_label})"
        ])
        return asm

    def _return(self):
        asm = [
            "@LCL", "D=M", "@R13", "M=D",
            "@5", "A=D-A", "D=M", "@R14", "M=D",
            "@SP", "AM=M-1", "D=M", "@ARG", "A=M", "M=D",
            "@ARG", "D=M+1", "@SP", "M=D"
        ]
        for offset, seg in ((1, "THAT"), (2, "THIS"), (3, "ARG"), (4, "LCL")):
            asm.extend(["@R13", "D=M", f"@{offset}", "A=D-A", "D=M", f"@{seg}", "M=D"])
        asm.extend(["@R14", "A=M", "0;JMP"])
        return asm

def main():
    if len(sys.argv) != 2:
        print("使用方式: python VMTranslator.py <檔案路徑.vm 或 資料夾路徑>")
        sys.exit(1)

    _, target = sys.argv
    target = os.path.normpath(target)
    translator = VMTranslator()
    asm_lines = []

    if os.path.isdir(target):
        vm_files = sorted(glob.glob(os.path.join(target, "*.vm")))
        dir_name = os.path.basename(target)
        output_path = os.path.join(target, f"{dir_name}.asm")
        # 只有包含 Sys.vm 的專案才需要加入 Bootstrap 啟動碼
        if any(os.path.basename(f) == "Sys.vm" for f in vm_files):
            asm_lines.extend(translator.get_bootstrap())
    else:
        vm_files = [target]
        root_path, _ = os.path.splitext(target)
        output_path = root_path + ".asm"

    for vm_file in vm_files:
        base_name, _ = os.path.splitext(os.path.basename(vm_file))
        translator.set_file(base_name)
        with open(vm_file, "r", encoding="utf-8") as f:
            for line in f:
                asm_lines.extend(translator.translate_line(line))

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(asm_lines) + "\n")
    print(f"成功產生: {output_path}")

if __name__ == "__main__":
    main()
