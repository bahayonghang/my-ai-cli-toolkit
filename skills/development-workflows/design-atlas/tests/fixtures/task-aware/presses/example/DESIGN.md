# Press room

## Colors

Paper #f2f5f4, white records, ink #162d32. Use #145c61 for links and focus. Use #982d16 with text for faults.

## Typography

Use system sans-serif and tabular numbers for measurements.

## Layout

Keep the hall filter and each press ID readable on a phone. Start with all halls, ascending press ID and no selection.

## Demo

The local file presses.js gives a single demonstration snapshot. Width and rated speed are machine specifications. Blocked counts are sheets held in the queue. Reading logs and archiving a record for this session are local operations. Reload restores the snapshot.

## Tasks

Open the comparison by default. Pair presses by ID with width above speed and the detail action directly below. Keep both measures visible on narrow screens. In the stoppage view, put the affected queue and route to the stopped press first. Show current status and inspection on each row. Keep the specifications in detail.

## State

Changing hall clears selection and restarts the list. Inspection selects the named press. Returning keeps the filtered position and focuses its control. After local archiving explain removal, clear selection and focus the next visible press or the previous one at the end. If none remain, focus the filter. Never change the input.
