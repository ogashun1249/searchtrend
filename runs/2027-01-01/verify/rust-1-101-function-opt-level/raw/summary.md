
### native — 速さ ms（中央値 [最小–最大] / 10回）
kernel | opt | none | speed | size | noopt
---|---|---|---|---|---|
sum_squares | -C opt-level=3 | 1.83 [1.77–3.52] | 1.81 [1.76–3.43] | 3.57 [3.44–6.67] | 15.75 [8.28–18.99]
sum_squares | -C opt-level=s | 4.09 [3.92–6.45] | 4.07 [3.81–6.08] | 3.63 [3.48–9.61] | 14.23 [8.28–18.29]
sum_squares | -C opt-level=z | 5.03 [3.46–8.43] | 4.57 [4.41–6.85] | 4.72 [3.45–7.49] | 9.51 [8.38–16.38]
scale | -C opt-level=3 | 0.94 [0.90–2.46] | 0.97 [0.91–1.72] | 4.14 [4.04–7.30] | 13.08 [9.66–18.12]
scale | -C opt-level=s | 3.53 [3.43–6.99] | 3.53 [3.49–5.64] | 4.17 [4.02–7.93] | 11.18 [9.59–18.73]
scale | -C opt-level=z | 4.16 [4.04–8.69] | 3.49 [3.44–6.85] | 4.36 [4.11–8.63] | 10.45 [9.68–18.63]
lcg | -C opt-level=3 | 3.23 [3.12–4.54] | 3.19 [3.14–3.29] | 3.23 [3.14–3.39] | 3.23 [3.14–3.59]
lcg | -C opt-level=s | 3.22 [3.15–3.33] | 3.19 [3.14–3.36] | 3.23 [3.14–3.35] | 3.25 [3.14–3.40]
lcg | -C opt-level=z | 3.20 [3.15–4.46] | 3.22 [3.17–3.70] | 3.27 [3.13–3.43] | 3.19 [3.14–3.32]
classify | -C opt-level=3 | 7.54 [7.47–9.24] | 7.65 [7.47–9.83] | 9.19 [8.03–10.36] | 18.67 [17.99–20.97]
classify | -C opt-level=s | 9.30 [8.91–10.90] | 7.55 [7.46–9.45] | 8.13 [7.87–9.58] | 19.09 [18.56–22.16]
classify | -C opt-level=z | 8.81 [8.38–10.91] | 7.61 [7.39–9.30] | 8.70 [8.38–11.13] | 20.43 [18.69–23.68]

### wasm_simd — 速さ ms（中央値 [最小–最大] / 10回）
kernel | opt | none | speed | size | noopt
---|---|---|---|---|---|
sum_squares | -C opt-level=3 | 6.46 [6.03–14.56] | 9.01 [6.00–15.53] | 6.62 [5.48–11.43] | 27.31 [26.33–34.47]
sum_squares | -C opt-level=s | 6.78 [4.61–8.80] | 5.37 [4.57–8.23] | 5.69 [5.48–11.15] | 26.98 [26.43–36.48]
sum_squares | -C opt-level=z | 6.58 [5.47–10.66] | 4.72 [4.58–16.17] | 6.20 [5.43–9.11] | 26.66 [26.38–27.41]
scale | -C opt-level=3 | 1.97 [1.29–2.55] | 1.98 [1.29–2.47] | 5.91 [4.62–9.00] | 12.79 [7.91–17.97]
scale | -C opt-level=s | 3.57 [3.47–6.71] | 5.76 [3.48–10.56] | 4.63 [4.50–9.71] | 8.00 [7.90–19.31]
scale | -C opt-level=z | 5.07 [4.54–8.26] | 3.52 [3.47–6.49] | 4.71 [4.56–6.38] | 7.96 [7.88–15.83]
lcg | -C opt-level=3 | 3.23 [3.16–3.36] | 3.29 [3.13–3.55] | 3.20 [3.14–3.48] | 3.39 [3.15–4.90]
lcg | -C opt-level=s | 3.26 [3.12–3.94] | 3.21 [3.13–3.87] | 3.26 [3.12–3.89] | 3.31 [3.15–4.16]
lcg | -C opt-level=z | 3.21 [3.15–3.81] | 3.17 [3.13–3.91] | 3.20 [3.17–4.22] | 3.17 [3.12–3.30]
classify | -C opt-level=3 | 8.94 [8.18–10.44] | 8.72 [8.16–10.71] | 8.88 [8.11–11.32] | 13.02 [12.35–17.65]
classify | -C opt-level=s | 8.40 [8.05–10.82] | 8.48 [8.15–11.17] | 9.58 [8.18–12.02] | 13.56 [12.39–16.85]
classify | -C opt-level=z | 8.28 [8.18–11.89] | 8.26 [8.12–10.14] | 8.41 [8.18–10.67] | 12.49 [12.42–13.10]

### wasm_nosimd — 速さ ms（中央値 [最小–最大] / 10回）
kernel | opt | none | speed | size | noopt
---|---|---|---|---|---|
sum_squares | -C opt-level=3 | 5.39 [4.01–10.89] | 4.81 [4.01–9.74] | 7.54 [5.47–9.85] | 26.62 [26.34–29.22]
sum_squares | -C opt-level=s | 4.98 [4.61–8.63] | 5.16 [4.60–9.63] | 7.20 [5.43–9.82] | 26.92 [26.37–30.86]
sum_squares | -C opt-level=z | 6.18 [5.43–9.12] | 4.97 [4.63–8.63] | 5.81 [5.42–10.10] | 26.97 [26.45–29.28]
scale | -C opt-level=3 | 3.09 [3.04–5.65] | 3.10 [3.02–4.94] | 4.66 [4.52–8.34] | 8.03 [7.86–17.37]
scale | -C opt-level=s | 3.58 [3.46–7.05] | 3.51 [3.47–6.95] | 4.58 [4.51–9.52] | 7.98 [7.89–16.49]
scale | -C opt-level=z | 4.59 [4.53–7.85] | 3.52 [3.47–6.52] | 4.81 [4.52–8.26] | 8.37 [7.92–14.86]
lcg | -C opt-level=3 | 3.17 [3.13–5.23] | 3.22 [3.14–3.79] | 3.21 [3.15–3.38] | 3.18 [3.13–3.42]
lcg | -C opt-level=s | 3.18 [3.13–3.54] | 3.19 [3.13–5.10] | 3.27 [3.15–3.79] | 3.19 [3.14–3.58]
lcg | -C opt-level=z | 3.19 [3.17–3.57] | 3.21 [3.17–3.31] | 3.20 [3.14–3.87] | 3.21 [3.15–6.25]
classify | -C opt-level=3 | 8.28 [8.15–10.70] | 8.41 [8.15–10.66] | 8.21 [8.16–10.53] | 12.58 [12.38–15.01]
classify | -C opt-level=s | 8.47 [8.16–10.59] | 8.42 [8.13–11.78] | 8.60 [8.17–10.89] | 12.58 [12.39–14.92]
classify | -C opt-level=z | 8.37 [8.20–10.56] | 8.28 [8.18–10.38] | 9.10 [8.21–10.98] | 12.72 [12.36–16.40]

### native — 関数ごとの大きさ（命令数 / バイト数 / うち SIMD 命令数）
kernel | opt | none | speed | size | noopt
---|---|---|---|---|---|
sum_squares | -C opt-level=3 | 39 / 131B / simd 15 | 39 / 131B / simd 15 | 10 / 25B / simd 0 | 21 / 81B / simd 0
sum_squares | -C opt-level=s | 11 / 28B / simd 0 | 12 / 35B / simd 0 | 10 / 25B / simd 0 | 21 / 81B / simd 0
sum_squares | -C opt-level=z | 10 / 25B / simd 0 | 12 / 35B / simd 0 | 10 / 25B / simd 0 | 21 / 81B / simd 0
scale | -C opt-level=3 | 35 / 118B / simd 13 | 35 / 118B / simd 13 | 10 / 25B / simd 0 | 20 / 71B / simd 0
scale | -C opt-level=s | 11 / 28B / simd 0 | 13 / 37B / simd 0 | 10 / 25B / simd 0 | 20 / 71B / simd 0
scale | -C opt-level=z | 10 / 25B / simd 0 | 13 / 37B / simd 0 | 10 / 25B / simd 0 | 20 / 71B / simd 0
lcg | -C opt-level=3 | 43 / 153B / simd 0 | 43 / 153B / simd 0 | 10 / 30B / simd 0 | 19 / 73B / simd 0
lcg | -C opt-level=s | 11 / 32B / simd 0 | 13 / 41B / simd 0 | 10 / 30B / simd 0 | 19 / 73B / simd 0
lcg | -C opt-level=z | 10 / 30B / simd 0 | 13 / 41B / simd 0 | 10 / 30B / simd 0 | 19 / 73B / simd 0
classify | -C opt-level=3 | 54 / 173B / simd 0 | 54 / 173B / simd 0 | 53 / 153B / simd 0 | 101 / 290B / simd 0
classify | -C opt-level=s | 52 / 154B / simd 0 | 54 / 173B / simd 0 | 53 / 153B / simd 0 | 101 / 290B / simd 0
classify | -C opt-level=z | 53 / 153B / simd 0 | 54 / 173B / simd 0 | 53 / 153B / simd 0 | 101 / 290B / simd 0

### wasm_simd — 関数ごとの大きさ（命令数 / バイト数 / うち SIMD 命令数）
kernel | opt | none | speed | size | noopt
---|---|---|---|---|---|
sum_squares | -C opt-level=3 | 78 / 146B / simd 3 | 78 / 146B / simd 3 | 10 / 18B / simd 0 | 13 / 32B / simd 0
sum_squares | -C opt-level=s | 9 / 18B / simd 0 | 9 / 18B / simd 0 | 10 / 18B / simd 0 | 13 / 32B / simd 0
sum_squares | -C opt-level=z | 10 / 18B / simd 0 | 9 / 18B / simd 0 | 10 / 18B / simd 0 | 13 / 32B / simd 0
scale | -C opt-level=3 | 58 / 109B / simd 4 | 58 / 109B / simd 4 | 25 / 44B / simd 0 | 37 / 74B / simd 0
scale | -C opt-level=s | 25 / 44B / simd 0 | 25 / 44B / simd 0 | 25 / 44B / simd 0 | 37 / 74B / simd 0
scale | -C opt-level=z | 25 / 44B / simd 0 | 25 / 44B / simd 0 | 25 / 44B / simd 0 | 37 / 74B / simd 0
lcg | -C opt-level=3 | 70 / 149B / simd 0 | 70 / 149B / simd 0 | 43 / 79B / simd 0 | 73 / 152B / simd 0
lcg | -C opt-level=s | 44 / 79B / simd 0 | 44 / 79B / simd 0 | 43 / 79B / simd 0 | 73 / 152B / simd 0
lcg | -C opt-level=z | 43 / 79B / simd 0 | 44 / 79B / simd 0 | 43 / 79B / simd 0 | 73 / 152B / simd 0
classify | -C opt-level=3 | 107 / 193B / simd 0 | 107 / 193B / simd 0 | 109 / 196B / simd 0 | 180 / 349B / simd 0
classify | -C opt-level=s | 107 / 193B / simd 0 | 107 / 193B / simd 0 | 109 / 196B / simd 0 | 180 / 349B / simd 0
classify | -C opt-level=z | 109 / 196B / simd 0 | 107 / 193B / simd 0 | 109 / 196B / simd 0 | 180 / 349B / simd 0

### wasm_nosimd — 関数ごとの大きさ（命令数 / バイト数 / うち SIMD 命令数）
kernel | opt | none | speed | size | noopt
---|---|---|---|---|---|
sum_squares | -C opt-level=3 | 101 / 179B / simd 0 | 101 / 179B / simd 0 | 10 / 18B / simd 0 | 13 / 32B / simd 0
sum_squares | -C opt-level=s | 9 / 18B / simd 0 | 9 / 18B / simd 0 | 10 / 18B / simd 0 | 13 / 32B / simd 0
sum_squares | -C opt-level=z | 10 / 18B / simd 0 | 9 / 18B / simd 0 | 10 / 18B / simd 0 | 13 / 32B / simd 0
scale | -C opt-level=3 | 108 / 196B / simd 0 | 108 / 196B / simd 0 | 25 / 44B / simd 0 | 37 / 74B / simd 0
scale | -C opt-level=s | 25 / 44B / simd 0 | 25 / 44B / simd 0 | 25 / 44B / simd 0 | 37 / 74B / simd 0
scale | -C opt-level=z | 25 / 44B / simd 0 | 25 / 44B / simd 0 | 25 / 44B / simd 0 | 37 / 74B / simd 0
lcg | -C opt-level=3 | 70 / 149B / simd 0 | 70 / 149B / simd 0 | 43 / 79B / simd 0 | 73 / 152B / simd 0
lcg | -C opt-level=s | 44 / 79B / simd 0 | 44 / 79B / simd 0 | 43 / 79B / simd 0 | 73 / 152B / simd 0
lcg | -C opt-level=z | 43 / 79B / simd 0 | 44 / 79B / simd 0 | 43 / 79B / simd 0 | 73 / 152B / simd 0
classify | -C opt-level=3 | 107 / 193B / simd 0 | 107 / 193B / simd 0 | 109 / 196B / simd 0 | 180 / 349B / simd 0
classify | -C opt-level=s | 107 / 193B / simd 0 | 107 / 193B / simd 0 | 109 / 196B / simd 0 | 180 / 349B / simd 0
classify | -C opt-level=z | 109 / 196B / simd 0 | 107 / 193B / simd 0 | 109 / 196B / simd 0 | 180 / 349B / simd 0

### 成果物のファイルサイズ（バイト、debuginfo=0）
platform | opt | none | speed | size | noopt
---|---|---|---|---|---|
native | -C opt-level=3 | 4648208 | 4648208 | 4647840 | 4648240
native | -C opt-level=s | 4646600 | 4646664 | 4646600 | 4646888
native | -C opt-level=z | 4647488 | 4647552 | 4647488 | 4647776
wasm_simd | -C opt-level=3 | 1208 | 1209 | 797 | 1304
wasm_simd | -C opt-level=s | 798 | 799 | 797 | 1304
wasm_simd | -C opt-level=z | 797 | 799 | 797 | 1304
wasm_nosimd | -C opt-level=3 | 1229 | 1230 | 790 | 1297
wasm_nosimd | -C opt-level=s | 791 | 792 | 790 | 1297
wasm_nosimd | -C opt-level=z | 790 | 792 | 790 | 1297

### 検算値が設定間でそろっているか
- sum_squares: 異なる検算値 1 種類 -> ['1338417777324051264']
- scale: 異なる検算値 2 種類 -> ['-918731440', '18446744072790820176']
- lcg: 異なる検算値 1 種類 -> ['2124018848']
- classify: 異なる検算値 1 種類 -> ['20903333370']
- 同一設定内で検算値がぶれた組: 0
