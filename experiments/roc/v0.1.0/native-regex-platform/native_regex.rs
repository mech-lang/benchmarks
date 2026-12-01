//! In-process byte regex bindings for the Roc basic-cli platform.
use crate::roc_platform_abi::*;
use crate::{roc_host, roc_u8_list_from_slice};
use regex::bytes::{NoExpand, RegexBuilder};
use std::borrow::Cow;
use std::mem::ManuallyDrop;

type Bytes = RocListWith<u8, false>;

#[no_mangle]
pub extern "C" fn hosted_regex_count(pattern: RocStr, input: Bytes) -> NativeRegexCountResult {
    let host = roc_host();
    let result = match RegexBuilder::new(pattern.as_str()).unicode(false).build() {
        Ok(regex) => NativeRegexCountResult {
            tag: NativeRegexCountResultTag::Ok,
            payload: NativeRegexCountResultPayload {
                ok: ManuallyDrop::new(regex.find_iter(input.as_slice()).count() as u64),
            },
        },
        Err(err) => NativeRegexCountResult {
            tag: NativeRegexCountResultTag::Err,
            payload: NativeRegexCountResultPayload {
                err: ManuallyDrop::new(RocStr::from_str(&err.to_string(), host)),
            },
        },
    };
    // Roc transfers one reference to each argument to the host.
    unsafe {
        pattern.decref(host);
        input.decref(host);
    }
    result
}

#[no_mangle]
pub extern "C" fn hosted_regex_replace_all(
    pattern: RocStr,
    input: Bytes,
    replacement: Bytes,
) -> NativeRegexReplaceAllResult {
    let host = roc_host();
    let mut transfer_input = false;
    let result = match RegexBuilder::new(pattern.as_str()).unicode(false).build() {
        Ok(regex) => {
            let output = match regex.replace_all(input.as_slice(), NoExpand(replacement.as_slice()))
            {
                Cow::Borrowed(_) => {
                    transfer_input = true;
                    input
                }
                Cow::Owned(bytes) => roc_u8_list_from_slice(&bytes, host),
            };
            NativeRegexReplaceAllResult {
                tag: NativeRegexReplaceAllResultTag::Ok,
                payload: NativeRegexReplaceAllResultPayload {
                    ok: ManuallyDrop::new(output),
                },
            }
        }
        Err(err) => NativeRegexReplaceAllResult {
            tag: NativeRegexReplaceAllResultTag::Err,
            payload: NativeRegexReplaceAllResultPayload {
                err: ManuallyDrop::new(RocStr::from_str(&err.to_string(), host)),
            },
        },
    };
    unsafe {
        pattern.decref(host);
        replacement.decref(host);
        if !transfer_input {
            input.decref(host);
        }
    }
    result
}
