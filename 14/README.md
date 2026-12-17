# 從 Compiler 到 Gate：Nand2Tetris 學習總結

## 我從這門課學到什麼
這門課（nand2tetris /《The Elements of Computing Systems》）讓我把電腦從「最底層的邏輯閘」一路建到「可執行高階程式的完整系統」。我學到的不只是單一主題，而是一條完整的抽象層次：

- 高階語言如何被編譯成中間碼，再變成機器碼
- CPU、記憶體、暫存器如何協作執行指令
- 算術與記憶功能如何由更小的邏輯元件組成
- 所有複雜行為最終都能還原成 NAND / 基本邏輯閘的組合

## 整條流程（由上而下：Compiler => Gate） 

### 1. OS + Compiler（最高層軟體）
- **Compiler（Jack Compiler）**：把 Jack 高階語言（類別、方法、迴圈、條件、運算式）編譯成 VM 指令。
  - 對應作業：`10/`（語法分析/Tokenizer 相關）、`11/`（`JackCompiler.py`, `CompilationEngine.py`, `VMWriter.py` 等）。
- **OS（Jack OS）**：用 Jack 實作標準函式庫，提供程式常用服務。
  - 對應作業：`12/`（`Math.jack`, `Memory.jack`, `Array.jack`, `String.jack`, `Screen.jack`, `Keyboard.jack`, `Output.jack`, `Sys.jack`）。
  - 功能包含：乘除/平方根、記憶體配置、字串與陣列、螢幕繪圖、鍵盤輸入、輸出、系統啟動與停機。

### 2. VM：Virtual Machine（虛擬機）
- VM 是介於高階語言與組合語言之間的抽象層（stack-based VM）。
- VM 指令如 `push/pop`、`add/sub/neg`、`eq/gt/lt`、`label/goto/if-goto`、`function/call/return` 會被翻譯成 Hack Assembly。
- 對應作業：`08/`（`VMTranslator.py`，含 bootstrap、算術邏輯、流程控制、函式呼叫）。

### 3. Assembler（組譯器）
- 將 Hack Assembly（符號、標籤、A/C 指令）轉成 16-bit 機器碼（Hack binary）。
- 處理符號表（如 `R0-R15`, `SP`, `SCREEN`, `KBD`）、label 位址解析、指令編碼。
- 對應作業：`06/`（`HackAssembler.py`）。

### 4. Machine：Real CPU + Memory + Disk + IO（硬體執行層）
- **Machine Language / Program**：CPU 直接執行的 16-bit 指令。
  - 對應作業：`04/`（`mult/Mult.asm`, `fill/Fill.asm`，用 Hack 組合語言操作記憶體與 I/O）。
- **CPU + Memory + Computer**：由硬體元件組成可執行程式的電腦。
  - 對應作業：`05/`（`CPU.hdl`, `Memory.hdl`, `Computer.hdl`）。
  - `CPU.hdl`：取指/解碼/執行（A/D 暫存器、ALU 運算、jump 判斷、PC 更新）。
  - `Memory.hdl`：統合 RAM、Screen、Keyboard 的記憶體映射。
  - `Computer.hdl`：把 CPU、ROM、Memory 接起來形成完整 Hack 電腦。

### 5. Register + Memory + ALU（時序與算術元件）
- **Sequential Logic / Memory**：用 clock 儲存狀態。
  - 對應作業：`03/`（`Bit`, `Register`, `RAM8/64/512/4K/16K`, `PC`）。
- **ALU / Arithmetic**：負責加法與邏輯運算。
  - 對應作業：`02/`（`HalfAdder`, `FullAdder`, `Add16`, `Inc16`, `ALU`）。

### 6. Gates（最底層）
- 一切從基本邏輯閘開始：`Not`, `And`, `Or`, `Xor`, `Mux`, `DMux` 及其 16-bit / 多路版本。
- 對應作業：`01/`（各種 `.hdl` 邏輯閘實作與測試）。

## 一句話串起整條流程
我寫的 Jack 程式，會先由 **Compiler** 編成 **VM** 指令，再由 **VM Translator** 轉成 **Assembly**，經 **Assembler** 變成 **Machine Code**；接著 **CPU + Memory（Register/ALU/PC）** 在硬體上執行這些指令，而這些硬體元件最終都由 **Gates** 構成。OS 則在高階層提供程式可直接使用的基礎服務。  
（對應到本 repo：`01 -> 02 -> 03 -> 04 -> 05 -> 06 -> 08 -> 10/11 -> 12`）
