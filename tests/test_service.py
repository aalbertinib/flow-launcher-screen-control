"""Failure-path tests for the screen service (no hardware needed)."""

from __future__ import annotations

import asyncio
import threading
import time
import unittest
from contextlib import contextmanager
from dataclasses import replace
from unittest import mock

from screen_control import screens as screens_mod
from screen_control.screens import Feature, Level, ScreenService, _Hardware
from screen_control.win32 import Win32Error, ddc

from .test_logic import _screen


class ServiceTests(unittest.TestCase):
    def test_concurrent_queries_share_one_hardware_read(self) -> None:
        calls = 0
        lock = threading.Lock()

        def slow_snapshot(*_: object) -> list:
            nonlocal calls
            with lock:
                calls += 1
            time.sleep(0.2)
            return [_screen(1, "A", "")]

        async def scenario() -> list:
            service = ScreenService()
            service._hw.snapshot = slow_snapshot  # type: ignore[method-assign]
            try:
                return await asyncio.gather(*(service.screens() for _ in range(10)))
            finally:
                service.close()

        results = asyncio.run(scenario())
        self.assertEqual(calls, 1)
        self.assertTrue(all(r == results[0] for r in results))

    def test_cancelled_query_does_not_break_the_next_one(self) -> None:
        async def scenario() -> list:
            service = ScreenService()
            service._hw.snapshot = lambda *_: (time.sleep(0.2), [_screen(1, "A", "")])[1]  # type: ignore[method-assign]
            try:
                first = asyncio.ensure_future(service.screens())
                await asyncio.sleep(0.05)
                first.cancel()  # Flow cancels the previous query on each keystroke
                return await service.screens()
            finally:
                service.close()

        self.assertEqual(len(asyncio.run(scenario())), 1)

    def test_snapshot_error_is_reported_then_retried(self) -> None:
        attempts = 0

        def flaky(*_: object) -> list:
            nonlocal attempts
            attempts += 1
            if attempts == 1:
                raise Win32Error("boom")
            return [_screen(1, "A", "")]

        async def scenario() -> list:
            service = ScreenService()
            service._hw.snapshot = flaky  # type: ignore[method-assign]
            try:
                with self.assertRaises(Win32Error):
                    await service.screens()
                return await service.screens()
            finally:
                service.close()

        self.assertEqual(len(asyncio.run(scenario())), 1)

    def test_hung_hardware_times_out_instead_of_freezing(self) -> None:
        release = threading.Event()

        async def scenario() -> None:
            service = ScreenService()
            service._hw.snapshot = lambda *_: release.wait(5) and []  # type: ignore[method-assign]
            try:
                with mock.patch.object(screens_mod, "READ_TIMEOUT", 0.1):
                    with self.assertRaises(Win32Error):
                        await service.screens()
            finally:
                release.set()
                service.close()

        asyncio.run(scenario())

    def test_slow_refresh_falls_back_to_previous_values(self) -> None:
        release = threading.Event()
        calls = 0

        def snapshot(*_: object) -> list:
            nonlocal calls
            calls += 1
            if calls > 1:
                release.wait(5)  # a monitor stalls on the second refresh
            return [_screen(1, "A", "")]

        async def scenario() -> list:
            service = ScreenService()
            service._hw.snapshot = snapshot  # type: ignore[method-assign]
            try:
                await service.screens()
                with mock.patch.object(screens_mod, "STALE_WAIT", 0.1):
                    return await service.screens(max_age=0)
            finally:
                release.set()
                service.close()

        self.assertEqual(len(asyncio.run(scenario())), 1)

    def test_write_updates_cache_without_rereading(self) -> None:
        async def scenario() -> Level:
            service = ScreenService()
            service._hw.snapshot = lambda *_: [_screen(1, "A", "")]  # type: ignore[method-assign]
            service._hw.set_level = lambda key, feature, value, delta: 77  # type: ignore[method-assign]
            try:
                await service.screens()
                await service.set_level("path1", Feature.CONTRAST, value=77)
                return (await service.screens())[0].contrast
            finally:
                service.close()

        self.assertEqual(asyncio.run(scenario()), Level(77))


class PerformanceTests(unittest.TestCase):
    def test_recent_cache_answers_at_once_while_refreshing(self) -> None:
        release = threading.Event()
        calls = 0

        def snapshot(*_: object) -> list:
            nonlocal calls
            calls += 1
            if calls > 1:
                release.wait(5)
            return [_screen(1, "A", "")]

        async def scenario() -> float:
            service = ScreenService()
            service._hw.snapshot = snapshot  # type: ignore[method-assign]
            try:
                await service.screens()
                t = time.perf_counter()
                await service.screens(max_age=0)  # expired, but recent: no waiting
                return time.perf_counter() - t
            finally:
                release.set()
                service.close()

        self.assertLess(asyncio.run(scenario()), 0.05)

    def test_set_levels_runs_screens_in_parallel_and_reports_each(self) -> None:
        hw = _Hardware()
        screens = [_screen(1, "A", ""), _screen(2, "B", "")]

        def set_on(s, feature, value, delta):  # noqa: ANN001, ANN202
            time.sleep(0.2)
            if s.number == 2:
                raise Win32Error("no answer")
            return value

        with mock.patch.object(hw, "topology", lambda: screens), mock.patch.object(hw, "_set_level_on", set_on):
            t = time.perf_counter()
            results = hw.set_levels(["path1", "path2", "gone"], Feature.BRIGHTNESS, 30, None)
            elapsed = time.perf_counter() - t
        hw._pool.shutdown()
        self.assertLess(elapsed, 0.35)  # parallel, not 0.4 s
        self.assertEqual(results["path1"], 30)
        self.assertIsInstance(results["path2"], Win32Error)
        self.assertIsInstance(results["gone"], Win32Error)

    def test_absolute_write_skips_read_once_maximum_is_known(self) -> None:
        hw = _Hardware()
        screen = _screen(1, "A", "")
        reads: list[int] = []
        writes: list[tuple[int, int]] = []

        @contextmanager
        def fake_handle(_screen: object):  # noqa: ANN202
            yield 1

        def get_vcp(handle: int, code: int) -> tuple[int, int]:
            reads.append(code)
            return (10, 200)

        with mock.patch.object(ddc, "get_vcp", get_vcp), mock.patch.object(
            ddc, "set_vcp", lambda h, code, raw: writes.append((code, raw))
        ), mock.patch.object(hw, "_physical_handle", fake_handle):
            hw._set_level_on(screen, Feature.BRIGHTNESS, 50, None)  # max unknown: read
            hw._set_level_on(screen, Feature.BRIGHTNESS, 60, None)  # max cached: no read
            hw._set_level_on(screen, Feature.BRIGHTNESS, None, 5)  # relative: must read
        hw._pool.shutdown()
        self.assertEqual(len(reads), 2)
        self.assertEqual(writes, [(ddc.VCP_BRIGHTNESS, 100), (ddc.VCP_BRIGHTNESS, 120), (ddc.VCP_BRIGHTNESS, 20)])


class DdcFailureTests(unittest.TestCase):
    def test_unresponsive_monitor_is_skipped_for_a_while(self) -> None:
        hw = _Hardware()
        screen = _screen(1, "A", "")
        calls = 0

        def failing_get_vcp(handle: int, code: int) -> tuple[int, int]:
            nonlocal calls
            calls += 1
            raise ddc.DdcError("no answer")

        @contextmanager
        def fake_handle(_screen: object):  # noqa: ANN202
            yield 1

        with mock.patch.object(ddc, "get_vcp", failing_get_vcp), mock.patch.object(
            hw, "_physical_handle", fake_handle
        ):
            first = hw._with_ddc_levels(screen)
            second = hw._with_ddc_levels(screen)

        self.assertFalse(first.brightness.ok)
        self.assertEqual(first.brightness.error, "no answer")
        self.assertEqual(second.brightness.error, "no answer")
        self.assertEqual(calls, 1)  # brightness failed: contrast not tried, then skipped while cached

    def test_garbled_answer_is_asked_again_next_time(self) -> None:
        hw = _Hardware()
        hw._pool.shutdown()
        calls = 0

        def garbled(handle: int, code: int) -> tuple[int, int]:
            nonlocal calls
            calls += 1
            raise ddc.DdcError("garbled", 0xC0262585)  # what a monitor answers while it re-syncs

        @contextmanager
        def fake_handle(_screen: object):  # noqa: ANN202
            yield 1

        with mock.patch.object(ddc, "get_vcp", garbled), mock.patch.object(hw, "_physical_handle", fake_handle):
            hw._with_ddc_levels(_screen(1, "A", ""))
            hw._with_ddc_levels(_screen(1, "A", ""))
        self.assertEqual(calls, 2)

    def test_partial_support_keeps_working_feature(self) -> None:
        hw = _Hardware()

        def get_vcp(handle: int, code: int) -> tuple[int, int]:
            if code == ddc.VCP_CONTRAST:
                raise ddc.DdcError("unsupported")
            return (50, 100)

        @contextmanager
        def fake_handle(_screen: object):  # noqa: ANN202
            yield 1

        with mock.patch.object(ddc, "get_vcp", get_vcp), mock.patch.object(hw, "_physical_handle", fake_handle):
            s = hw._with_ddc_levels(_screen(1, "A", ""))
        self.assertEqual(s.brightness, Level(50))
        self.assertFalse(s.contrast.ok)


class ExternalSwitchTests(unittest.TestCase):
    def test_hdr_changed_outside_starts_the_settle_window(self) -> None:
        hw = _Hardware()
        states = iter([[_screen(1, "A", "", hdr=False)], [_screen(1, "A", "", hdr=True)], [_screen(1, "A", "", hdr=True)]])
        waits: list[float] = []
        with mock.patch.object(hw, "topology", lambda: next(states)), mock.patch.object(
            hw, "_wait_for_hdr_settle", lambda *_: waits.append(hw._settled_at)
        ):
            hw._settled_topology()
            before = time.monotonic()
            hw._settled_topology()
        hw._pool.shutdown()
        self.assertGreaterEqual(waits[-1], before + screens_mod.HDR_SETTLE - 0.5)

    def test_unchanged_hdr_does_not_wait(self) -> None:
        hw = _Hardware()
        with mock.patch.object(hw, "topology", lambda: [_screen(1, "A", "", hdr=True)]):
            hw._settled_topology()
            hw._settled_topology()
        hw._pool.shutdown()
        self.assertEqual(hw._settled_at, 0.0)


class MirroredScreenTests(unittest.TestCase):
    def test_unpaired_mirrored_screens_refuse_instead_of_guessing(self) -> None:
        phys = [ddc.PhysicalMonitor(1, "a"), ddc.PhysicalMonitor(2, "b")]

        @contextmanager
        def fake_open(_hmonitor: int):  # noqa: ANN202
            yield phys

        with mock.patch.object(ddc, "open_physical_monitors", fake_open), mock.patch.object(
            screens_mod.gdi, "enum_attached_monitor_interfaces", lambda _name: ["x"]
        ):
            with self.assertRaises(Win32Error):
                with screens_mod._PhysicalHandle(_screen(1, "A", "")):
                    pass


class HdrOrderTests(unittest.TestCase):
    def setUp(self) -> None:
        # The read-back after a switch has its own tests (RewriteAfterSwitchTests).
        patcher = mock.patch.object(_Hardware, "_rewrite_if_replaced", lambda *_: [])
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_profile_switches_hdr_before_writing_levels(self) -> None:
        hw = _Hardware()
        screens = [_screen(1, "A", "", hdr=False)]
        calls: list[str] = []

        def set_hdr(key: str, enable: bool | None) -> None:
            calls.append(f"hdr:{key}:{enable}")

        def set_on(s, feature, value, delta):  # noqa: ANN001, ANN202
            calls.append(f"{feature.value}:{value}")
            return value

        with mock.patch.object(hw, "topology", lambda: screens), mock.patch.object(
            hw, "set_hdr", set_hdr
        ), mock.patch.object(hw, "_set_level_on", set_on):
            errors = hw.apply_settings({"path1": {"hdr": True, "brightness": 30, "contrast": 60}})
        hw._pool.shutdown()
        self.assertEqual(errors, {})
        self.assertEqual(calls, ["hdr:path1:True", "brightness:30", "contrast:60"])

    def test_several_screens_switch_hdr_before_any_level_is_written(self) -> None:
        hw = _Hardware()
        screens = [_screen(1, "A", "", hdr=False), _screen(2, "B", "", hdr=True), _screen(3, "C", "", hdr=None)]
        calls: list[str] = []

        def set_on(s, feature, value, delta):  # noqa: ANN001, ANN202
            calls.append(f"{s.key}:{feature.value}")
            return value

        plan = {
            "path1": {"hdr": True, "brightness": 30},
            "path2": {"hdr": False, "brightness": 40},
            "path3": {"hdr": True, "brightness": 50},  # no HDR support: levels only
        }
        with mock.patch.object(hw, "topology", lambda: screens), mock.patch.object(
            hw, "set_hdr", lambda key, enable: calls.append(f"hdr:{key}")
        ), mock.patch.object(hw, "_wait_for_hdr_settle", lambda *_: calls.append("settle")), mock.patch.object(
            hw, "_set_level_on", set_on
        ):
            errors = hw.apply_settings(plan)
        hw._pool.shutdown()
        self.assertEqual(errors, {})
        self.assertEqual(calls[:4], ["settle", "hdr:path1", "hdr:path2", "settle"])
        self.assertCountEqual(calls[4:], ["path1:brightness", "path2:brightness", "path3:brightness"])

    def test_failed_hdr_switch_on_one_screen_still_applies_the_others(self) -> None:
        hw = _Hardware()
        screens = [_screen(1, "A", "", hdr=False), _screen(2, "B", "", hdr=False)]
        written: list[str] = []

        def set_hdr(key: str, enable: bool | None) -> None:
            if key == "path1":
                raise Win32Error("refused")

        def set_on(s, feature, value, delta):  # noqa: ANN001, ANN202
            written.append(s.key)
            return value

        with mock.patch.object(hw, "topology", lambda: screens), mock.patch.object(
            hw, "set_hdr", set_hdr
        ), mock.patch.object(hw, "_wait_for_hdr_settle", lambda *_: None), mock.patch.object(
            hw, "_set_level_on", set_on
        ):
            errors = hw.apply_settings({k: {"hdr": True, "brightness": 30} for k in ("path1", "path2")})
        hw._pool.shutdown()
        self.assertEqual(errors, {"path1": ["HDR: refused"]})
        self.assertCountEqual(written, ["path1", "path2"])

    def test_set_levels_waits_for_settle_before_reading_the_topology(self) -> None:
        hw = _Hardware()
        calls: list[str] = []

        def topology() -> list:
            calls.append("topology")
            return [_screen(1, "A", ""), _screen(2, "B", "")]

        with mock.patch.object(hw, "topology", topology), mock.patch.object(
            hw, "_wait_for_hdr_settle", lambda *_: calls.append("settle")
        ), mock.patch.object(hw, "_set_level_on", lambda s, f, v, d: v):
            hw.set_levels(["path1", "path2"], Feature.BRIGHTNESS, 30, None)
        hw._pool.shutdown()
        self.assertEqual(calls[:2], ["settle", "topology"])

    def test_background_refresh_waits_for_settle_before_reading(self) -> None:
        hw = _Hardware()
        hw._pool.shutdown()
        calls: list[str] = []

        def topology() -> list:
            calls.append("topology")
            return []

        with mock.patch.object(hw, "topology", topology), mock.patch.object(
            hw, "_wait_for_hdr_settle", lambda preemptible: calls.append(f"settle:{preemptible}")
        ):
            hw.snapshot(preemptible=True)
        self.assertEqual(calls, ["settle:True", "topology"])

    def test_refresh_waiting_for_settle_yields_to_a_user_command(self) -> None:
        hw = _Hardware()
        hw._pool.shutdown()
        hw._settled_at = time.monotonic() + 60
        hw.preempt.set()  # a user command is waiting
        with self.assertRaises(screens_mod._Preempted):
            hw._wait_for_hdr_settle(preemptible=True)

    def test_level_write_waits_until_hdr_switch_has_settled(self) -> None:
        hw = _Hardware()
        hw._pool.shutdown()
        hw._settled_at = 100.0
        with mock.patch.object(screens_mod.time, "monotonic", lambda: 98.5), mock.patch.object(
            screens_mod.time, "sleep"
        ) as sleep:
            hw._wait_for_hdr_settle()
        sleep.assert_called_once_with(1.5)

    def test_level_write_does_not_wait_without_a_recent_hdr_switch(self) -> None:
        hw = _Hardware()
        hw._pool.shutdown()
        with mock.patch.object(screens_mod.time, "sleep") as sleep:
            hw._wait_for_hdr_settle()
        sleep.assert_not_called()

    def test_hdr_switch_starts_the_settle_window(self) -> None:
        hw = _Hardware()
        hw._pool.shutdown()
        screen = _screen(1, "A", "", hdr=False)
        on = screens_mod.displayconfig.HdrState(True, True, True, False, 10, True)
        with mock.patch.object(hw, "topology", lambda: [screen]), mock.patch.object(
            screens_mod.displayconfig, "set_hdr"
        ), mock.patch.object(screens_mod.displayconfig, "get_hdr_state", lambda *_: on), mock.patch.object(
            screens_mod.time, "monotonic", lambda: 50.0
        ):
            hw.set_hdr("path1", True)
        self.assertEqual(hw._settled_at, 50.0 + screens_mod.HDR_SETTLE)

    def test_unchanged_hdr_does_not_start_the_settle_window(self) -> None:
        hw = _Hardware()
        hw._pool.shutdown()
        screen = _screen(1, "A", "", hdr=True)
        with mock.patch.object(hw, "topology", lambda: [screen]), mock.patch.object(
            screens_mod.displayconfig, "set_hdr"
        ) as set_hdr:
            hw.set_hdr("path1", True)
        set_hdr.assert_not_called()
        self.assertEqual(hw._settled_at, 0.0)


    def test_profile_waits_for_an_earlier_switch_before_reading_the_screens(self) -> None:
        hw = _Hardware()
        calls: list[str] = []

        def topology() -> list:
            calls.append("topology")
            return [_screen(1, "A", "")]

        with mock.patch.object(hw, "topology", topology), mock.patch.object(
            hw, "_wait_for_hdr_settle", lambda *_: calls.append("settle")
        ), mock.patch.object(hw, "_set_level_on", lambda s, f, v, d: v):
            hw.apply_settings({"path1": {"brightness": 30}})
        hw._pool.shutdown()
        self.assertEqual(calls[:2], ["settle", "topology"])


class RewriteAfterSwitchTests(unittest.TestCase):
    def _run(self, monitor: dict[Feature, int], written: dict[Feature, int], *, locked: bool = False) -> tuple[list, list]:
        """``monitor``: what it holds after the switch; ``locked``: it ignores writes."""
        hw = _Hardware()
        hw._pool.shutdown()
        rewrites: list = []

        def write(s, f, v, d):  # noqa: ANN001, ANN202
            rewrites.append((f, v))
            if not locked:
                monitor[f] = v
            return v

        with mock.patch.object(hw, "_read_level", lambda s, f: monitor[f]), mock.patch.object(
            hw, "_set_level_on", write
        ), mock.patch.object(screens_mod.time, "sleep"):
            errors = hw._rewrite_if_replaced(_screen(1, "A", ""), written)
        return rewrites, errors

    def test_level_the_monitor_replaced_is_written_again(self) -> None:
        monitor = {Feature.BRIGHTNESS: 50, Feature.CONTRAST: 60}
        rewrites, errors = self._run(monitor, {Feature.BRIGHTNESS: 20, Feature.CONTRAST: 60})
        self.assertEqual(rewrites, [(Feature.BRIGHTNESS, 20)])
        self.assertEqual(errors, [])
        self.assertEqual(monitor[Feature.BRIGHTNESS], 20)

    def test_rounding_difference_is_not_a_replacement(self) -> None:
        rewrites, _ = self._run({Feature.BRIGHTNESS: 21}, {Feature.BRIGHTNESS: 20})
        self.assertEqual(rewrites, [])

    def test_level_the_monitor_locks_in_hdr_is_reported(self) -> None:
        rewrites, errors = self._run({Feature.CONTRAST: 70}, {Feature.CONTRAST: 55}, locked=True)
        self.assertEqual(rewrites, [(Feature.CONTRAST, 55)])
        self.assertEqual(errors, ["contrast: the monitor keeps its own value in this HDR mode (70%)"])

    def test_unreadable_monitor_is_not_an_error(self) -> None:
        hw = _Hardware()
        hw._pool.shutdown()

        def fail(s, f):  # noqa: ANN001, ANN202
            raise ddc.DdcError("garbled")

        with mock.patch.object(hw, "_read_level", fail), mock.patch.object(screens_mod.time, "sleep"):
            errors = hw._rewrite_if_replaced(_screen(1, "A", ""), {Feature.BRIGHTNESS: 20})
        self.assertEqual(errors, [])

    def test_only_switched_screens_are_read_back(self) -> None:
        hw = _Hardware()
        screens = [_screen(1, "A", "", hdr=False), _screen(2, "B", "", hdr=False)]
        checked: list[str] = []
        with mock.patch.object(hw, "topology", lambda: screens), mock.patch.object(
            hw, "set_hdr", lambda key, enable: None
        ), mock.patch.object(hw, "_wait_for_hdr_settle", lambda *_: None), mock.patch.object(
            hw, "_set_level_on", lambda s, f, v, d: v
        ), mock.patch.object(hw, "_rewrite_if_replaced", lambda s, w: checked.append(s.key) or []):
            hw.apply_settings({"path1": {"hdr": True, "brightness": 30}, "path2": {"brightness": 30}})
        hw._pool.shutdown()
        self.assertEqual(checked, ["path1"])


class IdentityTests(unittest.TestCase):
    def test_monitors_with_the_same_edid_serial_do_not_share_settings(self) -> None:
        a, b, c = (replace(_screen(n, "LG", ""), identity=i) for n, i in ((1, "GSM5D24#1"), (2, "GSM5D24#1"), (3, "WAM#9")))
        ids = [s.identity for s in screens_mod._unique_identities([a, b, c])]
        self.assertEqual(ids, ["path1", "path2", "WAM#9"])


class FreshReadTests(unittest.TestCase):
    def test_fresh_read_waits_for_new_values_instead_of_the_cache(self) -> None:
        values = iter([10, 20])

        async def scenario() -> int | None:
            service = ScreenService()
            service._hw.snapshot = lambda *_: [replace(_screen(1, "A", ""), brightness=Level(next(values)))]  # type: ignore[method-assign]
            try:
                await service.screens()
                return (await service.screens(fresh=True))[0].brightness.value
            finally:
                service.close()

        self.assertEqual(asyncio.run(scenario()), 20)

    def test_preempted_refresh_without_a_cache_reads_again(self) -> None:
        calls = 0

        def snapshot(preemptible: bool) -> list:
            nonlocal calls
            calls += 1
            if preemptible:
                raise screens_mod._Preempted
            return [_screen(1, "A", "")]

        async def scenario() -> list:
            service = ScreenService()
            service._hw.snapshot = snapshot  # type: ignore[method-assign]
            try:
                service._cache = (time.monotonic() - 999, [])  # old values: this refresh may yield
                service._start_refresh()
                service.invalidate()  # a write dropped them meanwhile
                return await service.screens()
            finally:
                service.close()

        self.assertEqual(len(asyncio.run(scenario())), 1)
        self.assertEqual(calls, 2)


if __name__ == "__main__":
    unittest.main()


class PreemptionTests(unittest.TestCase):
    def test_background_refresh_yields_to_a_user_command(self) -> None:
        hw = _Hardware()
        screens = [_screen(1, "A", ""), _screen(2, "B", "")]

        @contextmanager
        def fake_handle(_screen: object):  # noqa: ANN202
            yield 1

        def slow_read(handle: int, code: int) -> tuple[int, int]:
            time.sleep(0.06)  # one DDC/CI read
            return (50, 100)

        with mock.patch.object(hw, "topology", lambda: screens), mock.patch.object(
            hw, "_physical_handle", fake_handle
        ), mock.patch.object(ddc, "get_vcp", slow_read):
            t = time.perf_counter()
            threading.Timer(0.03, hw.preempt.set).start()  # the user presses Enter mid-refresh
            with self.assertRaises(screens_mod._Preempted):
                hw.snapshot(preemptible=True)
            yielded_after = time.perf_counter() - t
            hw.preempt.set()
            self.assertEqual(len(hw.snapshot(preemptible=False)), 2)  # a refresh someone waits on never yields
        hw._pool.shutdown()
        self.assertLess(yielded_after, 0.2)  # instead of 4 reads x 60 ms
