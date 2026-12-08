"""Build postings using a single chain compaction or a cache-local radix split."""

from pathlib import Path


GATHER = r"""static void
hc_post_prepare(struct hc_matchfinder *mf)
{
	struct hc_post_page *page = &mf->pages[mf->active];
	const u8 *base = mf->base;
	u32 size = MIN((size_t)(mf->end - base) - 4, MATCHFINDER_WINDOW_SIZE);

	for (u32 n = 0; n < page->touched_count; n++)
		page->spans[page->touched[n]] = 0;
	u32 touched = 0;

	for (u32 i = 0; i < size; i++) {
		u32 word = get_unaligned_le32(base + i);
		u32 key = lz_hash(word, HC_HASH4_ORDER);
		u32 short_key = lz_hash(word & 0xFFFFFFU, HC_HASH3_ORDER);
		if (i == 0 && base == mf->input)
			key = short_key = 0;
		u32 before = page->spans[key];
		if (!before)
			page->touched[touched++] = key;
		page->spans[key] = i + 1;
		mf->prepare_previous[i] = (u16)before;
		page->keys[i] = key;
		mf->short_previous[i] = mf->short_heads[short_key];
		mf->short_heads[short_key] = (mf_pos_t)i;
	}

	/* Locate each bucket once. Fill it backwards to recover ascending positions. */
	u32 free = size;
	for (u32 n = 0; n < touched; n++) {
		u32 key = page->touched[n];
		u32 end = free;
		u32 next = page->spans[key];
		while (next) {
			u32 position = next - 1;
			page->positions[--free] = position;
			page->rank[position] = free;
			next = mf->prepare_previous[position];
		}
		page->spans[key] = (free << 16) | end;
	}
	page->touched_count = touched;
	page->indexed = size;
}

"""

RADIX = r"""static void
hc_post_prepare(struct hc_matchfinder *mf)
{
	struct hc_post_page *page = &mf->pages[mf->active];
	const u8 *base = mf->base;
	u32 size = MIN((size_t)(mf->end - base) - 4, MATCHFINDER_WINDOW_SIZE);
	u32 high[256] = {0};
	u32 cursor[256];

	for (u32 n = 0; n < page->touched_count; n++)
		page->spans[page->touched[n]] = 0;

	for (u32 i = 0; i < size; i++) {
		u32 word = get_unaligned_le32(base + i);
		u32 key = lz_hash(word, HC_HASH4_ORDER);
		u32 short_key = lz_hash(word & 0xFFFFFFU, HC_HASH3_ORDER);
		if (i == 0 && base == mf->input)
			key = short_key = 0;
		page->keys[i] = key;
		high[key >> 8]++;
		mf->short_previous[i] = mf->short_heads[short_key];
		mf->short_heads[short_key] = (mf_pos_t)i;
	}

	u32 remaining = 0;
	for (unsigned stripe = 0; stripe < 256; stripe++) {
		cursor[stripe] = remaining;
		remaining += high[stripe];
	}
	for (u32 i = 0; i < size; i++) {
		u32 key = page->keys[i];
		mf->stripe_records[cursor[key >> 8]++] = (key << 16) | i;
	}

	u32 touched = 0, begin = 0;
	for (unsigned stripe = 0; stripe < 256; stripe++) {
		u32 end = cursor[stripe];
		u32 key_begin = touched;
		for (u32 i = begin; i < end; i++) {
			u32 key = mf->stripe_records[i] >> 16;
			if (page->spans[key]++ == 0)
				page->touched[touched++] = key;
		}

		u32 start = begin;
		for (u32 n = key_begin; n < touched; n++) {
			u32 key = page->touched[n];
			u32 count = page->spans[key];
			page->spans[key] = (start << 16) | start;
			start += count;
		}

		for (u32 i = begin; i < end; i++) {
			u32 record = mf->stripe_records[i];
			u32 position = (u16)record;
			u32 slot = (u16)page->spans[record >> 16]++;
			page->positions[slot] = position;
			page->rank[position] = slot;
		}
		begin = end;
	}
	page->touched_count = touched;
	page->indexed = size;
}

"""

PHASE_TIME = r"""
#include <mach/mach_time.h>
#include <stdio.h>
static u64 post_pages, post_index_ticks, post_indexed_positions;

__attribute__((destructor))
static void
hc_post_report(void)
{
	mach_timebase_info_data_t scale;
	mach_timebase_info(&scale);
	fprintf(stderr, "posting-pages %llu %llu %llu\n",
		(unsigned long long)post_pages,
		(unsigned long long)(post_index_ticks * scale.numer / scale.denom),
		(unsigned long long)post_indexed_positions);
}

"""


def render(path, layout, profile):
    code = Path(path).read_text()
    start = code.index('static void\nhc_post_prepare(')
    end = code.index('static __attribute__((noinline)) void', start)
    if layout == 'ranges':
        body = code[start:end]
    else:
        body, scratch = {
            'gather': (GATHER, 'u16 prepare_previous[MATCHFINDER_WINDOW_SIZE];'),
            'radix': (RADIX, 'u32 stripe_records[MATCHFINDER_WINDOW_SIZE];'),
        }[layout]
        marker = '\tconst u8 *input;'
        assert code.count(marker) == 1
        code = code[:start] + body + code[end:]
        code = code.replace(marker, '\t' + scratch + '\n' + marker)
    if profile:
        marker = '\n{\n\tstruct hc_post_page *page'
        assert body.count(marker) == 1
        sampled = body.replace(marker, '\n{\n\tu64 started = mach_absolute_time();\n\tstruct hc_post_page *page')
        sampled = sampled.replace('\tpage->indexed = size;\n}', '\tpage->indexed = size;\n'
                                  '\tpost_index_ticks += mach_absolute_time() - started;\n'
                                  '\tpost_indexed_positions += size;\n\tpost_pages++;\n}')
        assert code.count(body) == 1
        code = code.replace(body, sampled)
        code = code.replace('#include "matchfinder_common.h"\n',
                            '#include "matchfinder_common.h"\n' + PHASE_TIME)
    return code
