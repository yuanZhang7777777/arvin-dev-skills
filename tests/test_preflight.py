import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).resolve().parents[1] / "skills/dev-ops-ship/scripts/preflight_check.py"


class PreflightTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="preflight-")
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
        self.git("init", "-b", "scratch")
        self.git("config", "core.autocrlf", "false")
        self.git("config", "core.quotepath", "true")

    def git(self, *args, data=None):
        return subprocess.run(
            ["git", *args], cwd=self.repo, env=self.env, input=data,
            check=True, capture_output=True, timeout=15,
        ).stdout

    def check(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", str(CHECK), "--repo", str(self.repo), *args],
            cwd=self.repo, env=self.env, capture_output=True, encoding="utf-8", timeout=30,
        )
        self.assertEqual(result.returncode, code, result.stderr or result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual(report["ok"], code == 0)
        return report

    def test_chinese_staged_and_tracked(self):
        (self.repo / "部署.sh").write_bytes(b"echo go\r\n")
        (self.repo / "坏.py").write_bytes(b"if :\n")
        (self.repo / "证书.pem").write_bytes(b"placeholder\n")
        self.git("add", ".")
        for args in ((), ("--scan-all-tracked",)):
            with self.subTest(args=args):
                report = self.check(*args, code=1)
                self.assertEqual(report["crlf_shell_scripts"], ["部署.sh"])
                self.assertEqual([e["file"] for e in report["python_syntax_errors"]], ["坏.py"])
                self.assertEqual(report["tracked_sensitive_files"], ["证书.pem"])
                for hint in ("LF", ".gitattributes", "git add --renormalize ."):
                    self.assertIn(hint, str(report["blockers"]))

    def test_clean_tree_ahead_of_upstream(self):
        # 用本地分支模拟上游，整个测试无需远程或用户 Git 身份。
        self.git("fast-import", "--quiet", data=(
            b"commit refs/heads/base\nmark :1\ncommitter Test <t@example.org> 1 +0000\n"
            b"data 4\nbase\n\n"
            b"commit refs/heads/feature\ncommitter Test <t@example.org> 2 +0000\n"
            b"data 4\nnext\nfrom :1\nM 100644 inline broken.py\ndata 5\nif :\n\n"
        ))
        self.git("switch", "feature")
        self.git("branch", "--set-upstream-to=base")
        report = self.check(code=1)
        self.assertEqual(report["dirty_count"], 0)
        self.assertEqual(report["scanned_file_count"], 1)
        self.assertEqual(report["python_syntax_errors"][0]["file"], "broken.py")

    def test_empty_scan_warns(self):
        report = self.check()
        self.assertEqual(report["scanned_file_count"], 0)
        self.assertIn("未扫描任何变更文件", str(report["warnings"]))
        self.assertIn("--scan-all-tracked", str(report["warnings"]))

    def test_autocrlf_worktree_only(self):
        self.git("config", "core.autocrlf", "true")
        (self.repo / "local.sh").write_bytes(b"echo local\r\n")
        self.git("add", ".")
        self.assertEqual(self.git("ls-files", "--eol").split()[:2], [b"i/lf", b"w/crlf"])
        report = self.check()
        self.assertEqual(report["crlf_shell_scripts"], [])
        for hint in ("local.sh", "docker build", "scp"):
            self.assertIn(hint, str(report["warnings"]))

    def test_crlf_index_with_lf_worktree(self):
        script = self.repo / "indexed.sh"
        script.write_bytes(b"echo bad\r\n")
        self.git("add", ".")
        script.write_bytes(b"echo fixed\n")
        self.assertEqual(self.check(code=1)["crlf_shell_scripts"], ["indexed.sh"])

    def test_untracked_crlf(self):
        (self.repo / "new.sh").write_bytes(b"echo ok\necho bad\r\n")
        self.assertEqual(self.check(code=1)["crlf_shell_scripts"], ["new.sh"])

    def test_lf_passes(self):
        (self.repo / "clean.sh").write_bytes(b"echo clean\n")
        self.git("add", ".")
        (self.repo / "new.sh").write_bytes(b"echo new\n")
        report = self.check()
        self.assertEqual(report["scanned_file_count"], 2)
        self.assertEqual(report["crlf_shell_scripts"], [])
        self.assertNotIn("CRLF", str(report["warnings"]))


if __name__ == "__main__":
    unittest.main()
