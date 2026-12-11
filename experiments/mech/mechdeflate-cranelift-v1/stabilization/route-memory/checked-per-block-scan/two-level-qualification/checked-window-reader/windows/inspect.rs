//! Read-only diagnostic views. These are independent of the consumer API.
use super::*;
impl Page<'_> {
    pub(crate) fn test_floor(&self) -> usize {
        self.words[PACKET_FLOOR] as usize
    }
    pub(crate) fn minimum_lazy(&self, position: usize) -> usize {
        ((self.words[position - self.base] >> 24) & 127) as usize
    }
    pub(crate) fn has_lazy(&self, position: usize) -> bool {
        self.words[position - self.base] & (1 << 31) != 0
    }
    pub(crate) fn has_packet(&self, position: usize) -> bool {
        self.words[position - self.base] & PACKET_FLAG != 0
    }
    pub(crate) fn packet_end(&self, position: usize) -> usize {
        let i = half(&self.words[PACKET_INDEX..PACKET_DATA], position - self.base);
        self.base + (self.words[PACKET_DATA + i - 1] & 65535) as usize
    }
}
