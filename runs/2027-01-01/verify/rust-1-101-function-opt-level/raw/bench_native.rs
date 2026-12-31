// x86_64 用の計測ハーネス。1回の起動で「暖機3回 + 計測1回」を行い、ms と検算値を出す。
use std::time::Instant;

include!("kernels.rs");

const N_ARR: usize = 65536;
const REP_ARR: usize = 200;
const N_LCG: usize = 2_000_000;
const N_BYTES: usize = 262144;
const REP_BYTES: usize = 5;

fn make_u32() -> Vec<u32> {
    let mut v = Vec::with_capacity(N_ARR);
    let mut x: u32 = 12345;
    for _ in 0..N_ARR {
        x = x.wrapping_mul(1664525).wrapping_add(1013904223);
        v.push(x >> 8);
    }
    v
}

fn make_bytes() -> Vec<u8> {
    let table = b"abcdefghijklmnopqrstuvwxyz ABC 0123456789 ,.;:\"\\\n\t!?-";
    let mut v = Vec::with_capacity(N_BYTES);
    let mut x: u32 = 999;
    for _ in 0..N_BYTES {
        x = x.wrapping_mul(1103515245).wrapping_add(12345);
        v.push(table[((x >> 16) as usize) % table.len()]);
    }
    v
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let kernel = args[1].as_str();
    let mut u32buf = make_u32();
    let mut i32buf: Vec<i32> = u32buf.iter().map(|&x| x as i32).collect();
    let mut bytes = make_bytes();
    let mut acc: u64 = 0;

    let run = |acc: &mut u64, u32buf: &mut Vec<u32>, i32buf: &mut Vec<i32>, bytes: &mut Vec<u8>| unsafe {
        match kernel {
            "sum_squares" => {
                for r in 0..REP_ARR {
                    // 同じ入力だと呼び出しがまとめられるので、毎回1要素だけ変える
                    u32buf[r & 63] ^= 1;
                    *acc = acc.wrapping_add(k_sum_squares(u32buf.as_ptr(), N_ARR));
                }
            }
            "scale" => {
                for _ in 0..REP_ARR {
                    k_scale(i32buf.as_mut_ptr(), N_ARR);
                }
                *acc = acc.wrapping_add(i32buf[0] as u64);
            }
            "lcg" => {
                *acc = acc.wrapping_add(k_lcg(7, N_LCG) as u64);
            }
            "classify" => {
                for r in 0..REP_BYTES {
                    bytes[r & 63] ^= 1;
                    *acc = acc.wrapping_add(k_classify(bytes.as_ptr(), N_BYTES) as u64);
                }
            }
            _ => panic!("unknown kernel"),
        }
    };

    for _ in 0..3 {
        run(&mut acc, &mut u32buf, &mut i32buf, &mut bytes);
    }
    let t = Instant::now();
    run(&mut acc, &mut u32buf, &mut i32buf, &mut bytes);
    let ms = t.elapsed().as_secs_f64() * 1000.0;
    println!("{:.4} {}", ms, acc);
}
