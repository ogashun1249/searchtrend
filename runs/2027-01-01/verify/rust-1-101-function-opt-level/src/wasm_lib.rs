#![no_std]
use core::panic::PanicInfo;

#[panic_handler]
fn ph(_: &PanicInfo) -> ! {
    loop {}
}

include!("kernels.rs");

static mut BUF: [u8; 262144] = [0; 262144];

#[no_mangle]
pub extern "C" fn buf_ptr() -> *mut u8 {
    core::ptr::addr_of_mut!(BUF) as *mut u8
}
