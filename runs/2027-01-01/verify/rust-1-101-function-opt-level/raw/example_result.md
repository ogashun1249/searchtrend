## example/optimize_demo.rs の結果
### -C opt-level=z
sum_plain: SIMD(xmm)命令 0 / 全命令 15
sum_fast: SIMD(xmm)命令 0 / 全命令 15
sum_small: SIMD(xmm)命令 0 / 全命令 15
sum_none: SIMD(xmm)命令 0 / 全命令 11
### -C opt-level=3
sum_plain: SIMD(xmm)命令 15 / 全命令 44
sum_fast: SIMD(xmm)命令 15 / 全命令 44
sum_small: SIMD(xmm)命令 0 / 全命令 15
sum_none: SIMD(xmm)命令 0 / 全命令 11
