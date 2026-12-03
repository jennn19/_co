# nand2tetris Project 12：作業系統 (Operating System)

本目錄對應 [nand2tetris](https://www.nand2tetris.org/)（《The Elements of Computing Systems》）的 **Project 12：Operating System**。目標是用 Jack 語言實作一套小型作業系統，讓先前完成的高階語言程式（Pong、Square、Average 等）能在 Hack 平台上執行。

## 專案簡介

Hack 電腦的 OS 由 8 個 Jack 類別組成，負責算術、字串、陣列、記憶體管理、文字輸出、圖形繪製、鍵盤輸入與程式執行控制。這些類別會被 Jack 編譯器自動產生的程式碼呼叫，例如 `*`、`/` 運算子會分別轉為 `Math.multiply`、`Math.divide`，而陣列與物件則依賴 `Memory.alloc`。

| 項目 | 內容 |
|------|------|
| 專案 | Project 12 — Operating System |
| 語言 | Jack |
| 平台 | Hack (16-bit) |
| 教材 | nand2tetris 第 12 章 |
| 目錄 | `_co/12` |

## 目錄結構

```
12/
├── Array.jack        # 陣列類別
├── Keyboard.jack     # 鍵盤輸入
├── Math.jack         # 數學運算
├── Memory.jack       # 記憶體存取與配置
├── Output.jack       # 文字輸出與字型
├── Screen.jack       # 圖形繪製
├── String.jack       # 字串處理
├── Sys.jack          # 系統服務（初始化、等待、停止）
├── ArrayTest/        # Array 測試程式與 .tst/.cmp
├── KeyboardTest/     # Keyboard 互動測試程式與結果截圖
├── MathTest/         # Math 測試程式與 .tst/.cmp
├── MemoryTest/       # Memory 測試程式、MemoryDiag 進階診斷
├── OutputTest/       # Output 測試程式與結果截圖
├── ScreenTest/       # Screen 測試程式與結果截圖
├── StringTest/       # String 測試程式與結果截圖
└── SysTest/          # Sys.wait 測試程式
```

## OS 類別說明

### Math
整數數學函式庫，皆以 O(n)（n = 16）方式實作。

- `init()`：初始化 `n` 與 `powersOfTwo`（2^0 … 2^15）。
- `multiply(x, y)`：以移位與加法實作乘法。
- `divide(x, y)`：以長除法（移位相減）實作整數除法。
- `sqrt(x)`：整數平方根。
- `max(a, b)` / `min(a, b)` / `abs(x)`：最大、最小、絕對值。

### String
字串物件，內部以字元陣列儲存。

- `new(maxLength)` / `dispose()`：建立與釋放。
- `length()` / `charAt(j)` / `setCharAt(j, c)`：長度與字元存取。
- `appendChar(c)` / `eraseLastChar()`：附加與刪除字元。
- `intValue()` / `setInt(val)`：字串與整數互轉。
- `newLine()` = 128、`backSpace()` = 129、`doubleQuote()` = 34。

### Array
- `new(size)`：向 `Memory.alloc` 取得記憶體並回傳陣列參考。
- `dispose()`：透過 `Memory.deAlloc` 釋放。

### Output
文字輸出，採固定 8×11 像素字型，畫面可容納 23 列 × 64 行字元。

- `init()` / `initMap()` / `create(...)` / `getMap(c)`：建立字型點陣表。
- `moveCursor(i, j)` / `printChar(c)` / `printString(s)` / `printInt(i)`。
- `println()` / `backSpace()`：換行與退格。

### Screen
圖形輸出，Hack 實體螢幕為 512 列 × 256 行像素。

- `init()` / `clearScreen()` / `setColor(b)`（黑 = true、白 = false）。
- `drawPixel(x, y)`、`drawLine(x1, y1, x2, y2)`、`drawRectangle(...)`、`drawCircle(x, y, r)`（r ≤ 181）。

### Keyboard
鍵盤輸入。

- `init()`。
- `keyPressed()`：回傳目前按下的鍵，無按鍵時回傳 0。
- `readChar()`：等待按鍵、回顯並回傳字元。
- `readLine(message)` / `readInt(message)`：讀取一行文字／整數，支援退格。

特殊鍵碼：換行 128、退格 129、方向鍵 130–133、Home 134、End 135、Page Up/Down 136–137、Insert 138、Delete 139、ESC 140、F1–F12 141–152。

### Memory
Hack RAM 共 32,768 個 16-bit 字組，堆積區約在 2048–16383。

- `init()`：初始化空閒串列。
- `peek(address)` / `poke(address, value)`：直接讀寫 RAM。
- `alloc(size)`：配置區塊並回傳基底位址。
- `deAlloc(o)`：回收區塊，供後續配置重複使用。

### Sys
- `init()`：依序初始化 Math、Memory、Screen、Output、Keyboard 等 OS 元件。
- `halt()`：停止程式執行。
- `wait(duration)`：等待約 duration 毫秒。
- `error(errorCode)`：顯示 `ERR<code>` 並停止。

## 測試程式

| 測試資料夾 | 測試重點 | 相關檔案 |
|------------|----------|----------|
| `ArrayTest` | `Array.new`、索引存取、`dispose` | `Main.jack`、`ArrayTest.tst`、`ArrayTest.cmp` |
| `MathTest` | 乘、除、平方根、max/min/abs | `Main.jack`、`MathTest.tst`、`MathTest.cmp` |
| `MemoryTest` | `peek/poke/alloc/deAlloc`、區塊不重疊 | `Main.jack`、`MemoryTest.tst`、`MemoryTest.cmp` |
| `MemoryTest/MemoryDiag` | 配置範圍、重疊、回收重用等進階診斷 | `Main.jack`、`MemoryDiag.tst`、`README.html` |
| `StringTest` | 建立、附加、修改、整數轉換 | `Main.jack`、結果截圖 |
| `OutputTest` | 字型、游標、字串與整數輸出 | `Main.jack`、結果截圖 |
| `ScreenTest` | 線、矩形、圓形繪製 | `Main.jack`、結果截圖 |
| `KeyboardTest` | `keyPressed`、`readChar`、`readLine`、`readInt` | `Main.jack`、結果截圖 |
| `SysTest` | `Sys.wait` 計時 | `Main.jack` |

部分測試以記憶體位址 `RAM[8000]` 起（`MemoryDiag` 使用 `RAM[17000]`）寫入結果，`.tst` 以 `vmstep` 執行後與 `.cmp` 比對。例如：

- `MathTest.cmp`：`6, -180, -18000, -18000, 0, 3, -3000, 0, 3, 181, 123, 123, 27, 32767`
- `MemoryTest.cmp`：`333, 334, 222, 122, 100, 10`
- `ArrayTest.cmp`：`222, 122, 100, 10`

## 編譯與執行

1. 使用 Jack 編譯器（例：`11/compiler` 內的編譯器）將本目錄所有 `.jack` 編譯成 `.vm`。
2. 以 nand2tetris 的 **VM Emulator** 載入編譯後的 `.vm` 與對應測試程式。
3. 執行 `.tst` 測試腳本（`load` → `repeat { vmstep }` → `output`），或直接互動執行 `KeyboardTest`、`ScreenTest`、`OutputTest`、`SysTest`。

> 注意：VM Emulator 內建官方 OS。若要驗證自己的實作，需將本目錄的 OS 類別一併編譯載入，而非使用內建版本。

## 目前狀態

各 `.jack` 檔目前保留官方介面註解與**空白方法骨架（stub）**，尚未填入實作；測試程式、`.tst` 與 `.cmp` 可直接沿用作為完成後的驗證依據。

## 參考資料

- nand2tetris 官方網站：<https://www.nand2tetris.org/>
- 課程教材：*The Elements of Computing Systems*, Chapter 12 — Operating System
- 原始專案：`projects/12`（Array、Keyboard、Math、Memory、Output、Screen、String、Sys）
