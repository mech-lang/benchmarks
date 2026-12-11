//! Install a producer page through the complete checked fill's native packet.
use super::{CHUNK, Consumer, ROW, WINDOW, read::Page};
use std::{ptr, slice};

const PACKET_WORDS: usize = 18;
const ROW_BYTES: usize = ROW * size_of::<u16>();

/// The packet still belongs to the synchronous original invocation. All
/// pointer lanes must have been proved by the compiler's typed packet bind
/// and owner guards. In particular both writable rows are initialized and
/// remain live through the call. An unrecognized geometry takes the serial
/// fill before any array is changed.
pub(crate) unsafe fn install(
    consumer: &mut Consumer<'_, '_>,
    data: &[u8],
    packet: &[usize; PACKET_WORDS],
) -> bool {
    let [start, stop, heads, head_len, head_rows, head_cols,
        links, link_len, link_rows, link_cols, source, source_len,
        source_rows, source_cols, head_cap, link_cap, _, _] = *packet;

    if start < WINDOW
        || start % CHUNK != 0
        || start.checked_add(CHUNK) != Some(stop)
        || source != data.as_ptr().addr()
        || source_len != data.len()
        || source_rows != 1
        || source_cols != source_len
        || [head_len, link_len, head_cols, link_cols] != [ROW; 4]
        || [head_rows, link_rows] != [1; 2]
        || head_cap < head_len
        || link_cap < link_len
        || heads == 0 || links == 0
        || heads % align_of::<u16>() != 0
        || links % align_of::<u16>() != 0
    {
        return false;
    }

    let Some(head_end) = heads.checked_add(ROW_BYTES) else {
        return false;
    };
    let Some(link_end) = links.checked_add(ROW_BYTES) else {
        return false;
    };
    let Some(source_end) = source.checked_add(source_len) else {
        return false;
    };
    let disjoint = |a, ae, b, be| ae <= b || be <= a;
    if !disjoint(heads, head_end, links, link_end)
        || !disjoint(heads, head_end, source, source_end)
        || !disjoint(links, link_end, source, source_end)
    {
        return false;
    }

    // The page borrow is scoped to this call. On a late page the original
    // phase receives the unchanged argument packet and original rows.
    consumer.prepared(data, start, |page: Page<'_>| {
        // SAFETY: the compiler established the two exclusive live rows.
        // The geometry checks above establish the complete fixed extents.
        let heads =
            unsafe { slice::from_raw_parts_mut(ptr::with_exposed_provenance_mut(heads), ROW) };
        let links =
            unsafe { slice::from_raw_parts_mut(ptr::with_exposed_provenance_mut(links), ROW) };
        page.install(start, stop, heads, links)
    }).unwrap_or(false)
}
