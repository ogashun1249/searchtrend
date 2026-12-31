## 1. 呼び出し元に展開（inline）されると属性が効かなくなるかの確認 (opt-level=3, codegen-units=1, inline(never) なし)
```
none_attr: 呼び出し元の命令数=397 SIMD命令数=38  残った k_* シンボル数=0
attr_size: 呼び出し元の命令数=391 SIMD命令数=38  残った k_* シンボル数=0
attr_speed: 呼び出し元の命令数=397 SIMD命令数=38  残った k_* シンボル数=0
attr_none: 呼び出し元の命令数=118 SIMD命令数=0  残った k_* シンボル数=4
```
