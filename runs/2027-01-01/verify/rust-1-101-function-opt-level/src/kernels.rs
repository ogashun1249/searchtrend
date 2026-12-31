// 4つの計測対象カーネル。属性は --cfg attr_speed / attr_size / attr_none で切り替える。
// attr_* を一つも渡さなければ「属性なし」。

// (1) SIMD になりやすい: u32 配列の二乗和
#[cfg_attr(force_noinline, inline(never))]
#[cfg_attr(attr_speed, optimize(speed))]
#[cfg_attr(attr_size, optimize(size))]
#[cfg_attr(attr_none, optimize(none))]
#[no_mangle]
pub unsafe extern "C" fn k_sum_squares(p: *const u32, n: usize) -> u64 {
    let mut acc: u64 = 0;
    let mut i = 0usize;
    while i < n {
        let v = *p.add(i) as u64;
        acc = acc.wrapping_add(v.wrapping_mul(v));
        i += 1;
    }
    acc
}

// (2) SIMD になりやすい: 配列の書き換え
#[cfg_attr(force_noinline, inline(never))]
#[cfg_attr(attr_speed, optimize(speed))]
#[cfg_attr(attr_size, optimize(size))]
#[cfg_attr(attr_none, optimize(none))]
#[no_mangle]
pub unsafe extern "C" fn k_scale(p: *mut i32, n: usize) {
    let mut i = 0usize;
    while i < n {
        let v = *p.add(i);
        *p.add(i) = v.wrapping_mul(3).wrapping_add(7);
        i += 1;
    }
}

// (3) SIMD にならない: 前の値に依存する計算 (LCG)
#[cfg_attr(force_noinline, inline(never))]
#[cfg_attr(attr_speed, optimize(speed))]
#[cfg_attr(attr_size, optimize(size))]
#[cfg_attr(attr_none, optimize(none))]
#[no_mangle]
pub unsafe extern "C" fn k_lcg(seed: u32, n: usize) -> u32 {
    let mut x = seed;
    let mut i = 0usize;
    while i < n {
        x = x.wrapping_mul(1664525).wrapping_add(1013904223);
        x ^= x >> 13;
        i += 1;
    }
    x
}

// (4) SIMD にならない: 分岐の多いバイト列の処理（単語数・数字・記号を数える）
#[cfg_attr(force_noinline, inline(never))]
#[cfg_attr(attr_speed, optimize(speed))]
#[cfg_attr(attr_size, optimize(size))]
#[cfg_attr(attr_none, optimize(none))]
#[no_mangle]
pub unsafe extern "C" fn k_classify(p: *const u8, n: usize) -> u32 {
    let mut words: u32 = 0;
    let mut digits: u32 = 0;
    let mut punct: u32 = 0;
    let mut in_word = false;
    let mut i = 0usize;
    while i < n {
        let c = *p.add(i);
        if (c >= b'a' && c <= b'z') || (c >= b'A' && c <= b'Z') {
            if !in_word {
                words = words.wrapping_add(1);
                in_word = true;
            }
        } else if c >= b'0' && c <= b'9' {
            digits = digits.wrapping_add(1);
            in_word = false;
        } else if c == b' ' || c == b'\n' || c == b'\t' {
            in_word = false;
        } else {
            punct = punct.wrapping_add(1);
            if c == b'"' || c == b'\\' {
                punct = punct.wrapping_add(1);
            }
            in_word = false;
        }
        i += 1;
    }
    words
        .wrapping_mul(1000003)
        .wrapping_add(digits.wrapping_mul(10007))
        .wrapping_add(punct)
}
