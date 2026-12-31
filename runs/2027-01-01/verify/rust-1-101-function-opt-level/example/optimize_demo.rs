// Rust 1.101 の #[optimize] の最小例。
// ビルド:
//   rustc --edition 2021 -C opt-level=z -C codegen-units=1 optimize_demo.rs -o demo
//   objdump -d --disassemble=sum_plain demo | grep -c xmm   # 0
//   objdump -d --disassemble=sum_fast  demo | grep -c xmm   # 0（-Oz では速度版でも SIMD にならない）
//   rustc --edition 2021 -C opt-level=3 -C codegen-units=1 optimize_demo.rs -o demo3
//   objdump -d --disassemble=sum_plain demo3 | grep -c xmm  # 15（SIMD になる）
//   objdump -d --disassemble=sum_small demo3 | grep -c xmm  # 0（size を付けると SIMD が消える）

#[inline(never)]
#[no_mangle]
pub fn sum_plain(v: &[u32]) -> u64 {
    // 中身が完全に同じだと4つが1つの関数にまとめられて比べられないので、定数だけ変えてある
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 1
}

#[optimize(speed)] // 全体が -Os/-Oz でも、この関数だけ速度優先にする
#[inline(never)]
#[no_mangle]
pub fn sum_fast(v: &[u32]) -> u64 {
    // 中身が完全に同じだと4つが1つの関数にまとめられて比べられないので、定数だけ変えてある
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 2
}

#[optimize(size)] // 全体が -O3 でも、この関数だけ小ささ優先にする
#[inline(never)]
#[no_mangle]
pub fn sum_small(v: &[u32]) -> u64 {
    // 中身が完全に同じだと4つが1つの関数にまとめられて比べられないので、定数だけ変えてある
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 3
}

#[optimize(none)] // 最適化をほぼ行わない（デバッグ用）。noinline も同時に付く
#[inline(never)]
#[no_mangle]
pub fn sum_none(v: &[u32]) -> u64 {
    // 中身が完全に同じだと4つが1つの関数にまとめられて比べられないので、定数だけ変えてある
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 4
}

fn main() {
    let v: Vec<u32> = (0..1000).collect();
    println!("{} {} {} {}", sum_plain(&v), sum_fast(&v), sum_small(&v), sum_none(&v));
}
