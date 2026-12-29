"""Listen for the Call Key, Trigger Keys and Direct Keys, and make Calls."""

import os
import random
import threading
import time
import winsound
from datetime import datetime
from collections.abc import Callable
from pathlib import Path

from . import winkeys

winkeys.make_dpi_aware()

import cv2  # noqa: E402
import keyboard  # noqa: E402
import mss  # noqa: E402
import numpy as np  # noqa: E402

from .arming import ArmingWindow, Kind, Outcome  # noqa: E402
from .beep import TONE_HZ, TONE_MS, DoubleBeep  # noqa: E402
from .eventlog import EventLog  # noqa: E402
from .instance_guard import claim  # noqa: E402
from .marks import RecentRegions, save_mark  # noqa: E402
from . import overlay  # noqa: E402
from . import tray  # noqa: E402
from .reader import REFERENCE_HEIGHT, read_menu, region_size  # noqa: E402
from .router import KeyEvent, KeyRouter  # noqa: E402
from .settings import Settings, load  # noqa: E402
from .startup import (  # noqa: E402
    ALREADY_RUNNING_NOTICE,
    Reporter,
    describe_startup,
    end_with_error,
    has_console,
    log_thread_failure,
    refuse_second_launch,
    started_message,
)
from .terminal_code import CodeReading, CodeStatus, code_area, read_terminal_code  # noqa: E402
from .terminal_prompt import TerminalPrompt, prompt_area, read_terminal_prompt  # noqa: E402
from .terminal_watch import CODE_READING_INTERVAL, TerminalWatch  # noqa: E402
from .terminal_watch import READING_INTERVAL as TERMINAL_READING_INTERVAL  # noqa: E402
from .winkeys import Key  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
LOG_PATH = ROOT / "logs" / "stratagem_caller.log"
# Screen regions saved by the Mark Key. Under fixtures/raw/, so not in version control.
MARKS_DIR = ROOT / "fixtures" / "raw" / "marks"
# The region each failed Terminal Key read looked at, to compare with what the player saw.
# Under logs/, so not in version control.
FAILED_CODES_DIR = ROOT / "logs" / "failed_codes"
# The menu region read when a Trigger Key beeped (Slot cannot be called), to see why.
# Under logs/, so not in version control.
FAILED_CALLS_DIR = ROOT / "logs" / "failed_calls"
# Regions kept for a mark: about 1 to 3 s of watching (about 3.6 MB each at 4K).
RECENT_REGIONS = 16

# Reading the menu before it has started to slide in is wasted work.
FIRST_READING_DELAY = 0.15
# How long after a Call's last key the menu is read again. The game closes the menu once it
# takes a Code, so a menu still open then means the Call did not go through.
CALL_CHECK_DELAY = 0.5


def _print_warning(text: str) -> None:
    print(f"  Warning: {text}")


class App:
    def __init__(
        self,
        settings: Settings,
        log: Callable[[str], None] = lambda text: None,
        tone: Callable[[int, int], None] = winsound.Beep,
        warn: Callable[[str], None] = _print_warning,
    ):
        """`tone(hz, ms)` sounds one tone and returns when it ends. `warn` hears of a problem
        the tool carries on through (the Overlay stopping)."""
        self.settings = settings
        self._log = log
        self._tone = tone
        self._warn = warn
        self.recent = RecentRegions(RECENT_REGIONS)
        self._marks = 0
        self._quit = threading.Event()  # ends the Overlay's thread and the tool's main loop
        self._overlay_thread: threading.Thread | None = None
        self._beep = DoubleBeep(tone=tone)
        self.on_pause_change: Callable[[], None] = lambda: None  # the Tray Icon follows the pause state
        self._pause_lock = threading.Lock()
        self.call_key = Key.named(settings.call_key)
        self.use_key = Key.named(settings.use_key)
        self.terminal_key = Key.named(settings.terminal_key)
        self.direction_keys = {d: Key.named(k) for d, k in settings.direction_keys.items()}

        # Set from the moment a send is decided until it has been typed, so the tool
        # never reacts to its own keys. Sends may overlap, so they are counted.
        self._sending = threading.Event()
        self._entering_code = threading.Event()  # a Terminal Key press is being read and typed
        self._sends_pending = 0
        self._count_lock = threading.Lock()
        self._send_lock = threading.Lock()
        self.router = KeyRouter(
            call_key=self.call_key,
            use_key=self.use_key,
            terminal_key=self.terminal_key,
            direct_keys={Key.named(k): code for k, code in settings.direct_keys.items()},
            trigger_keys={Key.named(k): slot for k, slot in settings.trigger_keys.items()},
            window_title=settings.window_title,
            clock=time.monotonic,
            foreground_title=winkeys.foreground_title,
            is_sending=self._sending.is_set,
            is_entering_code=self._entering_code.is_set,
            log=log,
        )

    # --- Overlay ---

    def start_overlay(self, monitor: dict) -> None:
        """Run the Overlay on its own thread, unless the settings turn it off, in which
        case no window is created."""
        self._overlay_thread = overlay.start_overlay(
            enabled=self.settings.overlay_enabled,
            key_caps=self.router.key_caps,
            red_key_caps=self.router.red_key_caps,
            terminal_key_cap=self.router.terminal_key_cap,
            slot_pitch=self.router.slot_pitch,
            monitor=monitor,
            stop=self._quit,
            on_failure=self._overlay_failed,
        )

    def _overlay_failed(self, error: Exception) -> None:
        self._warn(f"the Overlay stopped ({error!r}); Trigger Keys still work.")

    def stop(self) -> None:
        """Ask the tool to end: the Overlay closes and the main loop returns. Called for
        Quit in the Tray Icon's menu; Ctrl+C reaches the same shutdown."""
        self._quit.set()

    @property
    def quit_requested(self) -> bool:
        return self._quit.is_set()

    def shutdown(self) -> None:
        """Everything the tool put in place goes away: the Overlay's windows, and the
        keyboard hook and hotkeys, so every key goes back to the game. Safe to repeat."""
        self.stop()
        if self._overlay_thread is not None:
            self._overlay_thread.join(timeout=2)  # it closes its windows on the way out
        keyboard.unhook_all()

    # --- keyboard hook (must return quickly; True lets the key through) ---

    def on_event(self, event: keyboard.KeyboardEvent) -> bool:
        decision = self.router.handle(
            KeyEvent(event.scan_code, event.is_keypad, event.event_type, event.time)
        )
        if decision.start_watching is not None:
            threading.Thread(
                target=self._watch_menu, args=(decision.start_watching,), daemon=True
            ).start()
        if decision.start_terminal_watch is not None:
            threading.Thread(
                target=self._watch_terminal, args=(decision.start_terminal_watch,), daemon=True
            ).start()
        if decision.enter_code:
            self._entering_code.set()  # before the key's release arrives, so a second press is held back
            self._spawn(self._enter_code, sends=True)
        if decision.outcome is not None:
            # A Trigger Key decided at once from the Readings already taken.
            self._spawn(self._act, decision.outcome, sends=decision.outcome.sends_keys)
        if decision.direct_code is not None:
            self._spawn(self._direct_call, decision.direct_code, decision.direct_presses_call_key, sends=True)
        return decision.let_through

    def _spawn(self, target: Callable, *args, sends: bool) -> None:
        """Run `target` on its own thread. A send is marked as begun here, in the caller's
        thread, so no key of its own can arrive before the tool knows it is typing."""
        if sends:
            self._begin_send()
        threading.Thread(target=self._run, args=(target, args, sends), daemon=True).start()

    def _run(self, target: Callable, args: tuple, sends: bool) -> None:
        try:
            target(*args)
        finally:
            if sends:
                self._end_send()

    def _begin_send(self) -> None:
        with self._count_lock:
            self._sends_pending += 1
            self._sending.set()

    def _end_send(self) -> None:
        with self._count_lock:
            self._sends_pending -= 1
            if self._sends_pending == 0:
                self._sending.clear()

    # --- worker threads ---

    def _watch_menu(self, window: ArmingWindow) -> None:
        """Read the menu until the Arming Window ends: a Call, a hand back, the menu closing,
        the game losing focus, the safety limit, or a pause (which drops the window, so
        `is_current` turns false). Always returns when the watch is over."""
        try:
            with mss.MSS() as sct:
                monitor = sct.monitors[1]
                area = _menu_area(monitor)
                time.sleep(FIRST_READING_DELAY)
                while self.router.is_current(window):
                    region = np.asarray(sct.grab(area))[:, :, :3]
                    self.recent.add(time.monotonic(), region)
                    reading = read_menu(region, monitor["height"])
                    outcome = self.router.offer(window, reading)
                    if outcome is not None:
                        if outcome.sends_keys:
                            self._begin_send()  # before the watch ends and keys are free again
                        try:
                            trigger = self.router.finish(window, outcome)
                            if not outcome.ends_watch:
                                # A beep: keep reading while it sounds.
                                threading.Thread(target=self._act, args=(outcome,), daemon=True).start()
                                if outcome.kind is Kind.BEEP:
                                    self._save_failed_call(region)
                            else:
                                self._act(outcome, trigger)
                                return
                        finally:
                            if outcome.sends_keys:
                                self._end_send()
                    time.sleep(self.router.reading_delay(window))
        finally:
            # An error must not leave a watch with no worker (the next Call Key press would
            # only restart it). A no-op when the watch already ended.
            self.router.end_watch("reading stopped", only=window)

    def _watch_terminal(self, watch: TerminalWatch) -> None:
        """Read the Terminal Prompt until the Terminal watch ends: no prompt within 5 s of the
        Use Key press, the prompt gone for about a second, the game losing focus, the safety
        limit, or a pause (which drops the watch, so `terminal_is_current` turns false). Always
        returns when the watch is over.

        While the prompt reads INTERACT it also reads the Code, every CODE_READING_INTERVAL, so the
        Key Cap for the Terminal Key shows while a Code is read. It looks only between the tool's own
        typing: a Code being typed is changing under it."""
        try:
            with mss.MSS() as sct:
                monitor = sct.monitors[1]
                area = prompt_area(monitor)
                last_code_reading: float | None = None
                reading_codes = self.settings.overlay_enabled  # nothing shows the Key Cap otherwise
                while self.router.terminal_is_current(watch):
                    region = np.asarray(sct.grab(area))[:, :, :3]
                    prompt = read_terminal_prompt(region, monitor["height"])
                    self.router.offer_terminal(watch, prompt)
                    now = time.monotonic()
                    due = last_code_reading is None or now - last_code_reading >= CODE_READING_INTERVAL
                    if reading_codes and due and prompt is TerminalPrompt.INTERACT and not self._entering_code.is_set():
                        last_code_reading = now
                        try:
                            self.router.offer_terminal_code(watch, _read_code(sct, monitor))
                        except Exception as error:  # Losing the Key Cap must not lose the Terminal Key.
                            reading_codes = False
                            self._log(
                                f"Terminal watch: Code reading for the Key Cap failed, {error!r}; "
                                "no Key Cap for the rest of this watch"
                            )
                    time.sleep(TERMINAL_READING_INTERVAL)
        finally:
            # An error must not leave a watch with no worker (the Terminal Key would stay held
            # on a stale reading). A no-op when the watch already ended.
            self.router.end_terminal_watch("reading stopped", only=watch)

    def _enter_code(self) -> None:
        """The Terminal Key was pressed while the Terminal Prompt reads INTERACT: read the Code on the
        Terminal's screen now (one look, no retry) and type the directions not yet entered. A Code that
        cannot be read, or no Code, beeps. Runs as a send: the tool ignores its own keys meanwhile."""
        try:
            if not self.router.paused:
                self._read_and_type_code()
        finally:
            self._entering_code.clear()

    def _read_and_type_code(self) -> None:
        started = time.perf_counter()
        try:
            with mss.MSS() as sct:
                monitor = sct.monitors[1]
                region = np.asarray(sct.grab(code_area(monitor)))[:, :, :3]
            reading = read_terminal_code(region, monitor["height"])
        except Exception as error:
            self._log(f"Terminal Key: reading the Code failed, {error!r}")
            self._beep_for_code()
            raise
        took = f"read in {(time.perf_counter() - started) * 1000:.0f} ms"
        if reading.status is not CodeStatus.READ:
            what = "unreadable" if reading.status is CodeStatus.UNREADABLE else "not on screen"
            path = FAILED_CODES_DIR / f"{datetime.now():%Y%m%d-%H%M%S-%f}"[:-3]
            path = path.with_suffix(".png")
            self._log(f"Terminal Key: Code {what}, {reading.why} ({took}); region saved to {path.name}")
            self._beep_for_code()
            # Off the send path: a 4K PNG takes a while to write.
            threading.Thread(target=_save_region, args=(path, region, self._log), daemon=True).start()
        elif not reading.remaining:
            self._log(f"Terminal Key: Code {reading.code}, all {len(reading.code)} entered, nothing left to type ({took})")
        else:
            self._log(f"Terminal Key: Code {reading.code}, {reading.entered} entered, typing {reading.remaining} ({took})")
            with self._send_lock:
                self._tap_code(reading.remaining, until_paused=True)

    def _check_call(self, code: str, keys: str) -> None:
        """Read the menu once, CALL_CHECK_DELAY after a Call was typed. Still open means the game
        did not take the Code: log it and keep the region. A Call Key press since (a new Arming
        Window) means the player opened the menu again, which proves nothing either way. `keys` is
        how each direction was typed, for the log: the game now and then misses one."""
        time.sleep(CALL_CHECK_DELAY)
        if self.router.is_watching_menu():
            return
        try:
            with mss.MSS() as sct:
                monitor = sct.monitors[1]
                region = np.asarray(sct.grab(_menu_area(monitor)))[:, :, :3]
            reading = read_menu(region, monitor["height"])
        except Exception as error:  # A failed check must not look like a failed Call.
            self._log(f"Call {code}: check after typing failed, {error!r}")
            return
        if not reading.menu_open:
            return
        showing = sorted(slot for slot, shown in reading.codes.items() if shown == code)
        where = f"Slots {','.join(map(str, showing))} still show it" if showing else "its Code no longer shows"
        path = (FAILED_CALLS_DIR / f"{datetime.now():%Y%m%d-%H%M%S-%f}"[:-3]).with_suffix(".png")
        path = path.with_name(path.stem + "-not-taken.png")
        self._log(
            f"Call {code} not taken: menu still open {CALL_CHECK_DELAY:.1f} s later, {where}; "
            f"menu region saved to {path.name}; keys held/gap ms: {keys}"
        )
        _save_region(path, region, self._log)

    def _save_failed_call(self, region: np.ndarray) -> None:
        """Keep the menu region a beeping Trigger Key was decided on, off the reading thread."""
        path = (FAILED_CALLS_DIR / f"{datetime.now():%Y%m%d-%H%M%S-%f}"[:-3]).with_suffix(".png")
        self._log(f"Slot cannot be called: menu region saved to {path.name}")
        threading.Thread(target=_save_region, args=(path, region, self._log), daemon=True).start()

    def _beep_for_code(self) -> None:
        """The Terminal Key has no Code to enter: the Beep, and the Terminal Key's Key Cap flashes red
        in step with its tones (as a Slot's does for a Trigger Key)."""
        self.router.flash_terminal_key()
        self._beep.play()

    def _act(self, outcome: Outcome, trigger: Key | None = None) -> None:
        """Carry out what a Trigger Key came to. Once paused nothing is typed or tapped
        (a beep is only a sound). A key held when focus was lost, or a closed menu,
        needs nothing."""
        if outcome.kind is Kind.BEEP:
            self._beep.play()
        elif self.router.paused:
            return
        elif outcome.kind is Kind.CALL:
            keys = self._type(outcome.code)
            if not self.router.paused:
                # Off the send, so the player's keys are their own again meanwhile.
                threading.Thread(target=self._check_call, args=(outcome.code, keys), daemon=True).start()
        elif outcome.hands_back and trigger is not None:
            self._hand_back(trigger)

    def _hand_back(self, trigger: Key) -> None:
        with self._send_lock:
            self._tap(trigger)

    def _direct_call(self, code: str, press_call_key: bool) -> None:
        with self._send_lock:
            if press_call_key:
                self._tap(self.call_key, gap=self.settings.direct_key_pause_ms)
            keys = self._tap_code(code)
        self.router.close_window()
        if not self.router.paused:
            threading.Thread(target=self._check_call, args=(code, keys), daemon=True).start()

    def _type(self, code: str) -> str:
        with self._send_lock:
            return self._tap_code(code, until_paused=True)

    def _tap_code(self, code: str, until_paused: bool = False) -> str:
        """Type the Code. Returns how each direction was typed, such as "D 45/38 R 52/61"."""
        typed = []
        for direction in code:
            if until_paused and self.router.paused:
                break
            typed.append(f"{direction} {self._tap(self.direction_keys[direction])}")
        return " ".join(typed)

    def _tap(self, key: Key, gap: tuple[int, int] | None = None) -> str:
        """Press and release `key`. Returns the milliseconds it was really held and the gap
        after it, "held/gap", and says so if Windows refused either event."""
        started = time.perf_counter()
        pressed = winkeys.send(key, down=True)
        time.sleep(random.uniform(*self.settings.keystroke_ms) / 1000)
        released_at = time.perf_counter()
        released = winkeys.send(key, down=False)
        time.sleep(random.uniform(*(gap or self.settings.keystroke_ms)) / 1000)
        refused = " (refused by Windows)" if pressed is False or released is False else ""
        return f"{(released_at - started) * 1000:.0f}/{(time.perf_counter() - released_at) * 1000:.0f}{refused}"

    # --- mark ---

    def mark(self) -> None:
        """The player saw something unexpected: log what the tool believes now, and save
        the regions it last read plus one taken now. Runs on the Mark Key's thread."""
        self._marks += 1
        number, marked_at = self._marks, time.monotonic()
        self._log(f"MARK {number}: {self.router.describe()}")
        regions = self.recent.snapshot()
        threading.Thread(target=self._save_mark, args=(number, marked_at, regions), daemon=True).start()
        self._tone(1200, 60)

    def _save_mark(self, number: int, marked_at: float, regions: list) -> None:
        with mss.MSS() as sct:
            at_mark = np.asarray(sct.grab(_menu_area(sct.monitors[1])))[:, :, :3]
        folder = save_mark(MARKS_DIR, number, marked_at, regions, at_mark)
        print(f"mark {number}: saved {len(regions) + 1} screen regions to {folder}")

    # --- pause ---

    def toggle_pause(self) -> None:
        """Pause or resume. The pause hotkey and the Tray Icon's menu both come here, on their
        own threads, so the two always agree and the Tray Icon follows either."""
        with self._pause_lock:
            self.router.paused = not self.router.paused
            held = None
            if self.router.paused:
                # The workers see their watch is gone and exit. A Trigger Key still held is
                # given back to the game.
                held = self.router.end_watch("paused")
                self.router.end_terminal_watch("paused")
            if held is not None:
                self._spawn(self._hand_back, held, sends=True)
            self._tone(440 if self.router.paused else 880, 120)
            print("paused" if self.router.paused else "resumed")
        self.on_pause_change()


def _save_region(path: Path, region: np.ndarray, log: Callable[[str], None]) -> None:
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not cv2.imwrite(str(path), region):
            raise OSError("cv2.imwrite returned False")
    except Exception as error:
        log(f"could not save {path.name}, {error!r}")


def _read_code(sct, monitor: dict) -> CodeReading:
    """One look at the middle of the screen for the Code a Terminal shows."""
    region = np.asarray(sct.grab(code_area(monitor)))[:, :, :3]
    return read_terminal_code(region, monitor["height"])


def _menu_area(monitor: dict) -> dict:
    """The top-left screen region the reader needs."""
    width, height = region_size(monitor["height"])
    return {"left": monitor["left"], "top": monitor["top"], "width": width, "height": height}


def _open_log(log: Callable[[str], None]) -> None:
    """Open the event log in the default viewer. Runs on the Tray Icon's thread."""
    try:
        os.startfile(LOG_PATH)
    except OSError as error:
        log(f"Open log failed: {error!r}")
        print(f"  Warning: could not open {LOG_PATH}: {error}")


class _NoTray:
    """Stands in when no Tray Icon could be shown."""

    def notify(self, message: str) -> None:
        raise RuntimeError("there is no Tray Icon to show it")

    def stop(self) -> None:
        pass


def _make_tray(
    log: Callable[[str], None], *, paused: Callable[[], bool], toggle_pause: Callable[[], None], quit: Callable[[], None]
) -> tray.TrayIcon:
    running = tray.load_icon()
    icon = tray.TrayIcon(
        paused=paused,
        toggle_pause=toggle_pause,
        open_log=lambda: _open_log(log),
        quit=quit,
        running_image=running,
        paused_image=tray.greyed(running),
    )
    icon.start()
    return icon


def _start_tray(app: App, log: Callable[[str], None], report: Reporter) -> tray.TrayIcon | None:
    """Show the Tray Icon, or say why not: losing it must not lose the keyboard."""
    try:
        icon = _make_tray(log, paused=lambda: app.router.paused, toggle_pause=app.toggle_pause, quit=app.stop)
    except Exception as error:
        report.warning(f"the Tray Icon failed to start ({error!r}); only Ctrl+C in a terminal quits the tool.", notify=False)
        return None
    app.on_pause_change = icon.refresh
    return icon


def _bare_tray_icon(log: Callable[[str], None]):
    """Show a Tray Icon with nothing in its menu doing anything, just to carry a notice when the
    real one is not (yet) there: an error before it was shown (for example a settings.toml
    mistake), or a second launch."""
    try:
        return _make_tray(log, paused=lambda: False, toggle_pause=lambda: None, quit=lambda: None)
    except Exception as error:
        log(f"No Tray Icon to carry a notice: {error!r}")
        return _NoTray()


def _beep_once() -> None:
    winsound.Beep(TONE_HZ, TONE_MS)


def main() -> None:
    log = EventLog(LOG_PATH)
    report = Reporter(console=has_console(), log=log.write)
    threading.excepthook = log_thread_failure(log.write)
    app = tray_icon = lock = failure = None
    try:
        # Two copies would type every Call twice, so a second launch stops here, before anything
        # is hooked. The OS lets go of the lock when this process ends, however it ends.
        lock = claim()
        if lock is None:
            if has_console():
                print(f"{ALREADY_RUNNING_NOTICE}; this launch exits.")
            refuse_second_launch(tray=_bare_tray_icon(log.write), beep=_beep_once, log=log.write)
            return
        settings = load(ROOT / "settings.toml", ROOT / "codebook.toml")
        app = App(settings, log.write, warn=report.warning)
        with mss.MSS() as sct:
            monitor = dict(sct.monitors[1])
        tray_icon = _start_tray(app, log.write, report)
        warnings = describe_startup(report, settings, monitor["height"], LOG_PATH)
        if tray_icon is not None:
            report.notify = tray_icon.notify
            report.notify_safely(started_message(settings, warnings))
        app.start_overlay(monitor)
        keyboard.hook(app.on_event, suppress=True)
        keyboard.add_hotkey(settings.pause_key, app.toggle_pause)
        keyboard.add_hotkey(settings.mark_key, app.mark)
        # Ctrl+C here and Quit in the Tray Icon's menu both end up in the shutdown below.
        while not app.quit_requested:
            time.sleep(0.2)
    except KeyboardInterrupt:
        pass
    except Exception as error:
        failure = error
    finally:
        if app is not None:
            app.shutdown()  # every key goes back to the game before anything else
        if lock is not None:
            lock.release()  # so a relaunch is not refused while a stopped notice is still up
        if failure is None:
            if tray_icon is not None:
                tray_icon.stop()
        else:
            end_with_error(failure, log=log.write, tray=tray_icon or _bare_tray_icon(log.write))
        log.close()
    if failure is not None:
        raise failure
