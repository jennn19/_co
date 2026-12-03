import re

class JackTokenizer:
    SYMBOLS = r'([{}()\[\].,;+\-*/&|<>=~])'

    def __init__(self, filename):
        with open(filename, "r", encoding="utf-8") as f:
            self.source = f.read()

    def tokenize(self):
        text = self.source

        # 移除註解
        text = re.sub(r'//.*', '', text)
        text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)

        # 在符號前後加空格
        text = re.sub(self.SYMBOLS, r' \1 ', text)

        # 分割
        tokens = text.split()

        return tokens