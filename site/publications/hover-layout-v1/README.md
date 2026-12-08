# Hover scroll-anchoring regression

When the fixed-height hover readout is near the top of the viewport, the browser
can select its centered paragraph as the document scroll anchor. Replacing the
single-line prompt with a three-line description changes that paragraph's top.
Scroll anchoring compensates by scrolling the page, moving the plot beneath the
stationary pointer. Native hit testing can then switch the hover target and
change the description again.

The retained failing run has an 88-pixel readout before and after entry. Document
scroll moves from 498 to 478 pixels, and the plot's viewport top moves from
121.78125 to 141.78125 pixels. Its document top remains 619.78125 pixels. This is
browser scroll compensation, rather than a plot resize or a new axis range.

The fix sets `overflow-anchor: none` on `.chart-hover-details`, excluding that
changing output and its descendants from document anchor selection. The readout
retains its fixed slot, centered text and internal scrolling. Hover highlighting
and keyboard behavior retain their existing handlers.

`site/tests/hover-layout.mjs` places the readout at the viewport edge, moves a
real mouse onto a Lua median, then holds it stationary for 30 rendered frames.
The baseline fails with 20 pixels of movement. The fixed run passes six cases:
1440-, 900- and 390-pixel widths, each with Lua/Luau alone and all five Lua/Luau
execution variants. Both document scrolling and plot displacement remain zero,
including after pointer exit. Existing hover-behavior checks cover display
layers, keyboard focus, teardown and bounded chart mutations.

`before.json` and `after.json` retain the actual frame geometry. The publication
updates only the CSS rule and asset versions; timing data is unchanged.
