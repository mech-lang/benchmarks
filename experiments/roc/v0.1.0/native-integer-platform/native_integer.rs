//! Immutable GMP integers owned by Roc's reference-counted resource handles.
use crate::resources;
use crate::roc_host;
use crate::roc_platform_abi::*;
use rug::{ops::DivRounding, Integer};
use std::cmp::Ordering;
use std::mem::ManuallyDrop;

type Handle = *mut u64;

fn owned(value: Integer) -> Handle {
    resources::box_resource(value, roc_host()).unwrap_or_else(|e| {
        eprintln!("Cannot allocate integer: {e}");
        std::process::exit(1)
    })
}

// Hosted functions own one reference to each argument. Restrict the native
// borrow to the callback and finish it before releasing those references.
fn unary<T>(handle: Handle, op: impl FnOnce(&Integer) -> T) -> T {
    let value = op(unsafe { resources::resource_ref(handle) });
    resources::release(handle, roc_host());
    value
}

fn binary<T>(a: Handle, b: Handle, op: impl FnOnce(&Integer, &Integer) -> T) -> T {
    let left: &Integer = unsafe { resources::resource_ref(a) };
    let right = if a == b {
        left
    } else {
        unsafe { resources::resource_ref(b) }
    };
    let value = op(left, right);
    resources::release(a, roc_host());
    resources::release(b, roc_host());
    value
}

#[no_mangle]
pub extern "C" fn hosted_integer_from_i64(value: i64) -> Handle {
    owned(Integer::from(value))
}

#[no_mangle]
pub extern "C" fn hosted_integer_add(a: Handle, b: Handle) -> Handle {
    owned(binary(a, b, |x, y| Integer::from(x + y)))
}

#[no_mangle]
pub extern "C" fn hosted_integer_subtract(a: Handle, b: Handle) -> Handle {
    owned(binary(a, b, |x, y| Integer::from(x - y)))
}

#[no_mangle]
pub extern "C" fn hosted_integer_multiply(a: Handle, b: Handle) -> Handle {
    owned(binary(a, b, |x, y| Integer::from(x * y)))
}

#[no_mangle]
pub extern "C" fn hosted_integer_times_u64(a: Handle, factor: u64) -> Handle {
    owned(unary(a, |x| Integer::from(x * factor)))
}

#[no_mangle]
pub extern "C" fn hosted_integer_floor_div(a: Handle, b: Handle) -> BigIntegerFloorDivResult {
    let quotient = binary(a, b, |x, y| {
        (y.cmp0() != Ordering::Equal).then(|| Integer::from(x.div_floor(y)))
    });
    match quotient {
        Some(q) => BigIntegerFloorDivResult {
            tag: BigIntegerFloorDivResultTag::Ok,
            payload: BigIntegerFloorDivResultPayload { ok: ManuallyDrop::new(owned(q)) },
        },
        None => BigIntegerFloorDivResult {
            tag: BigIntegerFloorDivResultTag::Err,
            payload: BigIntegerFloorDivResultPayload { err: [] },
        },
    }
}

#[no_mangle]
pub extern "C" fn hosted_integer_equal(a: Handle, b: Handle) -> bool {
    binary(a, b, |x, y| x == y)
}

#[no_mangle]
pub extern "C" fn hosted_integer_decimal(a: Handle) -> RocStr {
    unary(a, |x| RocStr::from_str(&x.to_string_radix(10), roc_host()))
}
