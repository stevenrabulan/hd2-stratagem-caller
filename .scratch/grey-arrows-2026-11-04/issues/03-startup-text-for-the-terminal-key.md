# 03: Startup text says the Terminal Key reads the Code

**What to build:** The startup lines (terminal and log) describe what the Terminal Key does now: at a Terminal it reads the Code and types the directions not yet entered.

Today the line still ends "(beeps for now: the Code is not read yet)", left from before the Code was read.

**Found:** 2026-11-04 21:20:13 startup in `logs/stratagem_caller.log`.

**Blocked by:** None (can start immediately)

**Status:** resolved

- [x] The startup line no longer says the Code is not read, and says the Terminal Key types the Code
- [x] Any test that checks the startup text is updated and passes

## Comments

**Hand-back (2026-11-04).** Startup line is now `Use Key [e] at a Terminal, then Terminal Key [1] types the Code (the directions not yet entered)`. Changed `stratagem_caller/startup.py`; new test `test_startup_says_the_terminal_key_types_the_code` in `tests/test_startup.py` (red first, then green). README already described the Code as read, no change. No em-dashes. Suite: 702 passed. Review: diff is one string plus one test; no findings. Takes effect on next launch of the tool.
