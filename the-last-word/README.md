# THE LAST WORD

A distraction-free dark-mode writing app with one rule: stop typing for 5 seconds and everything disappears.

## Features
- 5-second countdown with progress bar and WAITING / WRITING / warning / TIME'S UP states
- Live word and character counts
- NEW SESSION button with confirmation

## Technologies
Python 3 and Tkinter (standard library only).

## Structure
    the-last-word/
    ├── main.py
    ├── requirements.txt
    ├── README.md
    ├── .gitignore
    └── assets/README.md

## Requirements and running
Install Python 3.8+ from python.org (keep "tcl/tk and IDLE" selected on Windows), then:

    python main.py

## Disappearing text
The countdown starts with your first non-space character. Typing, Backspace, Delete, cut and paste restart it. Arrow keys, clicks and resizing do not. Emptying the box yourself returns to WAITING. Undo is disabled, so vanished text is gone. The countdown pauses while the New Session confirmation is open.

## How the timer works
- Text changes are detected with Tkinter's `<<Modified>>` event, which covers keyboard and mouse edits.
- `after(100, ...)` schedules each update and its ID is stored in `timer_id`.
- `after_cancel()` removes the pending update before a new countdown starts, so only one loop exists.
- `time.monotonic()` measures real elapsed time, so late callbacks cause no drift.
- A generation number makes any stale callback exit without doing anything.
