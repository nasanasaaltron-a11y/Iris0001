# Interface and accessibility

## Current journey

The sidebar selects a project and opens Code review, Assistant, Tasks or History. The review editor and findings are side by side on large screens. On narrow screens the sections stack. The example uses synthetic parking data.

| Action | Success state | Failure or empty state to test |
| --- | --- | --- |
| Open Python source | File name, code and line counts agree | Oversized or unsupported files leave existing work intact |
| Edit reviewed code | Stale findings are cleared | Avoid stale results after a delayed response |
| Review and save | Saved time and new history row appear | A failure leaves editable code and offers retry |
| Select a line | Focus moves to the matching code | Blank lines, tabs and a horizontally scrolled editor stay aligned |
| Add task from finding | Task links back to review | Repeat click does not create duplicate work |
| Change project | Visible project, records and selection agree | Failed switch preserves the old state. See I01 |
| Open Model settings | List downloaded models or show clear help | Offline state leaves non-AI controls usable |

## Design guidance

Preserve the dark background, mint primary action, legible code font and restrained accent colors in [app.css](../frontend/app.css). Use concise labels. Retain written severity and state for people who cannot distinguish colors. Distinguish a preview from a save, a prepared message from a send and an approved operation from a completed one.

## Proposed acceptance checks

- Test 360, 768 and 1440 CSS-pixel widths and 200% zoom. Keep code scrolling inside its editor. The page should not scroll sideways.
- Tab through model settings, editor, finding links and feedback. Use Escape to exit a dialog and verify return focus. Check meaningful names for icon buttons and read errors with a screen reader.
- Check a Hindi project name, long text, a large review, no findings, offline mode, an interrupted request and a duplicate submission. Never fabricate success to fill an empty panel.
- Use a local resize test for layout. A real phone connection needs an approved transport. Never open the loopback service to a LAN for a screenshot.
