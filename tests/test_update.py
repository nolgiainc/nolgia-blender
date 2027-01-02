# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 NOLGIA Inc
"""core/update.py: the line that says a newer plugin is out. Which version
counts as newer, what the line says, when NOLGIA's list is read, and that
nothing shows when it cannot be read."""

import threading
import time
import unittest

import support

from core import APP
from core import update
from core.api import ApiClient, ApiError, NetworkError
from core.mainthread import Quiet
from core.update import PRODUCT, UpdateCheck, is_newer, notice_for, parse_version


def catalog(version="0.3.0", **row):
    return {"apps": [{"id": "final_cut", "status": "coming_soon", "plugin_version": ""},
                     dict({"id": APP, "status": "available", "plugin_version": version, "page_slug": "the-page",
                           "release_note": "It is faster."}, **row)]}


class VersionTest(unittest.TestCase):
    def test_newer(self):
        for newer, older in (("0.3.1", "0.3.0"), ("0.10.0", "0.9.9"), ("1.0", "0.9.9"), ("0.3.0.1", "0.3"),
                             ("0.4.0", "0.4.0-beta.1"), ("0.4.0-beta.2", "0.4.0-beta.1"), ("v0.3.1", "0.3.0"),
                             ("0.4.0-beta.10", "0.4.0-beta.9"), ("0.4.0-rc", "0.4.0-9"), ("0.4.0-beta.1", "0.4.0-beta")):
            self.assertTrue(is_newer(newer, older), (newer, older))
            self.assertFalse(is_newer(older, newer), (older, newer))

    def test_the_same_is_not_newer(self):
        for a, b in (("0.3.0", "0.3.0"), ("0.3", "0.3.0"), ("v0.3.0", "0.3.0"), ("0.3.0+build5", "0.3.0")):
            self.assertFalse(is_newer(a, b), (a, b))
            self.assertFalse(is_newer(b, a), (b, a))

    def test_not_a_version(self):
        for text in ("", "latest", "0.3.x", "0..3", "0.3.0 beta", "-1", None, 3, ["0.3.0"]):
            self.assertIsNone(parse_version(text), text)
            self.assertFalse(is_newer(text, "0.1.0"), text)
            self.assertFalse(is_newer("9.0.0", text), text)


class NoticeTest(unittest.TestCase):
    def notice(self, answer, running="0.2.0", dismissed=""):
        return notice_for(answer, running=running, dismissed=dismissed)

    def test_what_the_line_says(self):
        self.assertEqual(self.notice(catalog()), {
            "version": "0.3.0", "text": "Update %s: you have 0.2.0, and 0.3.0 is out." % PRODUCT,
            "note": "It is faster.", "url": "https://nolgia.ai/plugins/the-page"})

    def test_no_line_when_this_one_is_the_newest(self):
        self.assertIsNone(self.notice(catalog("0.2.0")))
        self.assertIsNone(self.notice(catalog("0.1.9")))

    def test_no_line_for_a_plugin_that_is_not_out(self):
        self.assertIsNone(self.notice(catalog(status="coming_soon")))
        self.assertIsNone(self.notice(catalog(status=None)))

    def test_not_now_hides_that_version_and_older_ones_only(self):
        self.assertIsNone(self.notice(catalog(), dismissed="0.3.0"))
        self.assertIsNone(self.notice(catalog(), dismissed="0.4.0"))
        self.assertEqual(self.notice(catalog("0.3.1"), dismissed="0.3.0")["version"], "0.3.1")
        self.assertIsNotNone(self.notice(catalog(), dismissed="what"))

    def test_the_note_is_one_short_line(self):
        self.assertEqual(self.notice(catalog(release_note="  One\n two  "))["note"], "One two")
        self.assertEqual(self.notice(catalog(release_note=None))["note"], "")
        self.assertEqual(self.notice(catalog(release_note=7))["note"], "")
        long = self.notice(catalog(release_note="word " * 100))["note"]
        self.assertLessEqual(len(long), update.MAX_NOTE)
        self.assertTrue(long.endswith("..."))

    def test_only_a_page_of_ours(self):
        for slug in ("../login", "a/b", "https://evil.test", "", None, 5, "x\n", "x" * 65):
            self.assertEqual(self.notice(catalog(page_slug=slug))["url"], "https://nolgia.ai/plugins", repr(slug))

    def test_anything_unexpected_is_no_line(self):
        for answer in (None, [], "x", {}, {"apps": None}, {"apps": {}}, {"apps": [None, 3]}, {"apps": [{"id": APP}]},
                       catalog(version=None), catalog(version=3), catalog(version="soon")):
            self.assertIsNone(self.notice(answer), answer)


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.now = 1000.0
        self.answers = []   # what the next reads get: a list, or an error to raise
        self.reads = 0
        self.kept = ""
        self.opened, self.logs, self.bumps = [], [], 0
        self.allowed = True
        self.check = UpdateCheck(self.read, lambda: self.kept, self.keep, self.opened.append, bump=self.bump,
                                 log=self.logs.append, allowed=lambda: self.allowed, running="0.2.0",
                                 clock=lambda: self.now, spread=lambda: 0.0)

    def read(self):
        self.reads += 1
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        return answer

    def keep(self, version):
        self.kept = version

    def bump(self):
        self.bumps += 1

    def settle(self):
        """Tick until the read under way, if any, has been taken."""
        self.check.tick()
        end = time.monotonic() + 5
        while self.check._reading:
            self.assertLess(time.monotonic(), end)
            time.sleep(0.002)
            self.check.tick()

    def test_nothing_is_read_before_start(self):
        self.settle()
        self.now += 10 * update.EVERY
        self.settle()
        self.assertEqual(self.reads, 0)

    def test_the_line_and_its_two_buttons(self):
        self.answers = [catalog()]
        self.check.start()
        self.settle()
        self.assertEqual(self.check.notice["version"], "0.3.0")
        self.assertEqual(self.logs, ["%s 0.3.0 is out (this is 0.2.0)." % PRODUCT])
        self.assertEqual(self.bumps, 1)
        self.check.open()
        self.assertEqual(self.opened, ["https://nolgia.ai/plugins/the-page"])
        self.assertIsNotNone(self.check.notice, "the line stays after Update")
        self.check.not_now()
        self.assertIsNone(self.check.notice)
        self.assertEqual((self.kept, self.bumps), ("0.3.0", 2))
        self.check.open()
        self.check.not_now()
        self.assertEqual((len(self.opened), self.bumps), (1, 2), "nothing left to press")

    def test_read_again_after_about_six_hours(self):
        self.answers = [catalog("0.2.0"), catalog("0.3.0"), catalog("0.3.0")]
        self.check.start()
        self.settle()
        self.assertIsNone(self.check.notice)
        self.now += update.EVERY - 1
        self.settle()
        self.assertEqual(self.reads, 1)
        self.now += 1
        self.settle()
        self.assertEqual((self.reads, self.check.notice["version"]), (2, "0.3.0"))
        self.now += update.EVERY
        self.settle()
        self.assertEqual((self.reads, self.bumps, len(self.logs)), (3, 1, 1), "the same line is not drawn again")

    def test_not_now_lasts_until_the_next_version(self):
        self.answers = [catalog("0.3.0"), catalog("0.3.0"), catalog("0.3.1")]
        self.check.start()
        self.settle()
        self.check.not_now()
        self.now += update.EVERY
        self.settle()
        self.assertIsNone(self.check.notice)
        self.now += update.EVERY
        self.settle()
        self.assertEqual(self.check.notice["version"], "0.3.1")

    def test_a_read_that_does_not_work_says_nothing_and_comes_sooner(self):
        self.answers = [NetworkError("offline"), ApiError(503), ValueError("not JSON"), catalog(), NetworkError("x")]
        self.check.start()
        self.settle()
        for reads in (2, 3, 4):
            self.assertEqual((self.check.notice, self.logs, self.bumps), (None, [], 0))
            self.now += update.TRY_AGAIN
            self.settle()
            self.assertEqual(self.reads, reads)
        self.assertEqual(self.check.notice["version"], "0.3.0")
        self.now += update.EVERY
        self.settle()
        self.assertEqual((self.reads, self.check.notice["version"]), (5, "0.3.0"), "what was known stays")

    def test_nothing_goes_out_while_the_app_may_not_go_online(self):
        self.answers = [catalog()]
        self.allowed = False
        self.check.start()
        self.settle()
        self.assertEqual(self.reads, 0)
        self.allowed = True
        self.now += update.TRY_AGAIN
        self.settle()
        self.assertEqual(self.check.notice["version"], "0.3.0")

    def test_the_main_thread_never_waits_and_one_read_runs_at_a_time(self):
        gate, threads = threading.Event(), []

        def slow():
            threads.append(threading.current_thread())
            gate.wait(5)
            return catalog()

        self.check._read = slow
        self.check.start()
        began = time.monotonic()
        for _ in range(50):
            self.check.tick()
        self.assertLess(time.monotonic() - began, 1.0)
        self.now += 10 * update.EVERY
        self.check.tick()
        self.assertEqual(self.check.notice, None)
        gate.set()
        self.settle()
        self.assertEqual((len(threads), self.check.notice["version"]), (1, "0.3.0"))
        self.assertIsNot(threads[0], threading.main_thread())
        self.assertTrue(threads[0].daemon, "it never keeps the app from closing")

    def test_an_answer_after_stop_changes_nothing(self):
        gate = threading.Event()
        self.check._read = lambda: gate.wait(5) and catalog()
        self.check.start()
        self.check.tick()
        self.check.stop()
        gate.set()
        time.sleep(0.05)
        self.check.tick()
        self.assertEqual((self.check.notice, self.bumps), (None, 0))

    def test_the_read_waits_while_an_operator_runs(self):
        # Blender's own lock problem (mainthread.Quiet): no thread of ours runs Python during a hold.
        self.answers = [catalog()]
        self.check._quiet = Quiet()
        self.check._quiet.hold()
        self.check.start()
        self.check.tick()
        time.sleep(0.05)
        self.assertEqual(self.reads, 0)
        self.check._quiet.release()
        self.settle()
        self.assertEqual(self.reads, 1)


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.server = support.start_mock()
        self.addCleanup(self.server.stop)

    def test_the_list_is_read_without_the_sign_in(self):
        api = ApiClient(self.server.base_url, support.TOKEN)
        with self.assertRaises(ApiError):
            api.list_desktop_apps()
        support.call(self.server, "POST", "/mock/desktop-apps", {"plugin_version": "99.0.0", "release_note": "New."})
        notice = notice_for(api.list_desktop_apps())
        self.assertEqual((notice["version"], notice["note"]), ("99.0.0", "New."))
        self.assertTrue(notice["url"].startswith("https://nolgia.ai/plugins/"), notice["url"])

        sent = []
        send = api._opener.open
        api._opener.open = lambda req, **kwargs: sent.append((req, kwargs)) or send(req, **kwargs)
        api.list_desktop_apps()
        self.assertFalse(sent[0][0].has_header("Authorization"))
        self.assertEqual(sent[0][1]["timeout"], 5.0)


if __name__ == "__main__":
    unittest.main()
