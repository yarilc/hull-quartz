"""Opt-in real rootless Podman checks using disposable state and no credentials."""
import base64
import errno
import json
import os
from pathlib import Path
import pty
import select
import shutil
import subprocess
import sys
import tempfile
import termios
import time
import unittest
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine_runtime_cases import SessionEngineTests  # noqa: F401  (shared session engine cases)
from common_runtime_cases import CommonRuntimeTests  # noqa: F401  (shared runtime cases)

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / 'hull-quartz.sh'
IMAGE = os.environ.get('HULL_QUARTZ_IMAGE', 'localhost/hull-quartz:latest')
ENABLED = os.environ.get('HULL_RUNTIME_TESTS') == '1'


def terminal_shell(command, script, env, cwd, timeout=90):
    """Wait for interactive Bash, then feed one command through a PTY."""
    master, slave = pty.openpty()
    settings = termios.tcgetattr(slave)
    settings[3] &= ~termios.ECHO
    termios.tcsetattr(slave, termios.TCSANOW, settings)
    process = subprocess.Popen(command, stdin=slave, stdout=slave, stderr=slave,
                               cwd=cwd, env=env, start_new_session=True)
    os.close(slave)
    output = bytearray()
    sent = False
    encoded = base64.b64encode(script.encode()).decode()
    payload = f'exec /bin/bash -euc "$(printf %s {encoded} | base64 -d)"\n'.encode()
    deadline = time.monotonic() + timeout
    try:
        while time.monotonic() < deadline:
            if select.select([master], [], [], 0.1)[0]:
                try:
                    chunk = os.read(master, 65536)
                except OSError as exc:
                    if exc.errno == errno.EIO:
                        break
                    raise
                if not chunk:
                    break
                output.extend(chunk)
            if not sent and (b'$ ' in output or b'# ' in output):
                os.write(master, payload)
                sent = True
            if process.poll() is not None and not select.select([master], [], [], 0)[0]:
                break
        else:
            raise AssertionError('Runtime terminal timed out:\n' + output.decode(errors='replace'))
        status = process.wait(timeout=5)
        return subprocess.CompletedProcess(command, status, output.decode(errors='replace'), '')
    finally:
        if process.poll() is None:
            # Terminate this test's process group, including the attached client.
            import signal
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
                process.wait()
        os.close(master)


@unittest.skipUnless(ENABLED, 'set HULL_RUNTIME_TESTS=1 for real rootless Podman checks')
class RuntimeTests(unittest.TestCase):


    @classmethod
    def setUpClass(cls):
        # Explicit opt-in failures remain failures, not skipped verification.
        info = subprocess.run(['podman', 'info', '--format',
                               '{{.Host.Security.Rootless}} {{.Host.OS}}'],
                              capture_output=True, text=True, timeout=20)
        if info.returncode or info.stdout.strip() != 'true linux':
            raise AssertionError('Real Linux rootless Podman is required:\n' + info.stdout + info.stderr)
        image = subprocess.run(['podman', 'image', 'exists', IMAGE], timeout=20)
        if image.returncode:
            raise AssertionError('Build the runtime image before opting into tests: ' + IMAGE)

    def setUp(self):
        parent = Path(os.environ.get('PI_TEST_ROOT', str(ROOT / '.test-state')))
        parent.mkdir(parents=True, exist_ok=True)
        self.base = Path(tempfile.mkdtemp(prefix='pi-runtime-', dir=parent)).resolve()
        self.addCleanup(shutil.rmtree, self.base)
        self.project = self.base / ('project with spaces-' + uuid.uuid4().hex[:12])
        self.project.mkdir()
        # The synthetic home, with the default toolchain library, stays outside
        # the base so a worktree launch never exposes it through the workspace.
        self.home = Path(tempfile.mkdtemp(prefix='pi-home-', dir=parent)).resolve()
        self.addCleanup(shutil.rmtree, self.home)
        self.state = self.home / '.pi'
        self.state.mkdir(mode=0o700)
        (self.home / '.agents').mkdir(mode=0o700)
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o700,
                         'Select a native Linux PI_TEST_ROOT or use tests/run-runtime.sh')
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith('PI_') and k not in ('CONTAINER_CONNECTION', 'ANTHROPIC_API_KEY', 'OPENAI_API_KEY', 'GOOGLE_API_KEY', 'GITHUB_TOKEN')}
        native_tmp = self.home / 'session-tmp'
        native_tmp.mkdir(mode=0o700)
        self.env.update(HOME=str(self.home), TMPDIR=str(native_tmp), HULL_QUARTZ_IMAGE=IMAGE,
                        HULL_QUARTZ_NETWORK='unrestricted', HULL_QUARTZ_MAINTENANCE='1')
        # Sessions start without their container engine, which SessionEngineTests
        # covers: a session then needs no engine image and one container fewer
        # (always-start-session-engine, design D8).
        self.env['HULL_QUARTZ_ENGINE'] = '0'

    def shell(self, script, *options, **env):
        return terminal_shell(['bash', str(WRAPPER), '--hull-shell', *options],
                              script, self.env | env, self.project, timeout=90)

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def engine(self, *args, **kwargs):
        return subprocess.run(['podman', *args], capture_output=True, text=True,
                              timeout=kwargs.pop('timeout', 30), **kwargs)

    def pipe_shell(self, script, timeout=60):
        return subprocess.run(['bash', str(WRAPPER), '--hull-shell'],
                              input=script, capture_output=True, text=True,
                              env=self.env, cwd=self.project, timeout=timeout)

    def piped(self, script, timeout=120, cwd=None, args=(), **env):
        return subprocess.run(['bash', str(WRAPPER), *args, '--hull-shell'], input=script, capture_output=True,
                              text=True, env=self.env | env, cwd=cwd or self.project, timeout=timeout)

    def test_native_pi_help_version_npm_git_and_no_bun(self):
        for arg in ('--version', '--help'):
            result = subprocess.run(['bash', str(WRAPPER), arg], env=self.env,
                                    cwd=self.project, capture_output=True, text=True, timeout=60)
            self.assert_success(result)
            self.assertTrue(result.stdout.strip())
        # npm installs a local tarball: actual Pi npm: flow without registry credentials.
        fixture = self.project / 'extension'
        fixture.mkdir()
        (fixture / 'package.json').write_text(json.dumps({'name':'pi-acceptance-fixture','version':'1.0.0','pi':{'extensions':['index.js']}}))
        (fixture / 'index.js').write_text('export default function () {}\n')
        self.assert_success(self.pipe_shell('set -e\nif command -v bun >/dev/null; then exit 9; fi\ncd extension\nnpm pack --ignore-scripts\ncd ..\npi install "npm:$PWD/extension/pi-acceptance-fixture-1.0.0.tgz"\npi install -l "npm:$PWD/extension/pi-acceptance-fixture-1.0.0.tgz"\ngit init -q\ngit -c user.name=Test -c user.email=test@example.invalid commit --allow-empty -qm initial\n'))
        self.assertTrue((self.state / 'agent/npm/node_modules/pi-acceptance-fixture').is_dir())
        self.assertTrue((self.project / '.pi/npm/node_modules/pi-acceptance-fixture').is_dir())
        for path in self.state.rglob('*'):
            self.assertEqual(path.stat().st_uid, os.getuid(), str(path))
        self.assert_success(self.shell('set -e\ngit worktree add -qb test-worktree ../sibling\ntest -d ../sibling/.git || test -f ../sibling/.git', '--hull-git-worktree'))
        self.assert_success(self.pipe_shell('test ! -e ../sibling/.git\n'))

    def test_build_context_excludes_sensitive_and_unknown_inputs(self):
        context = self.base / 'context'
        context.mkdir()
        shutil.copyfile(ROOT / '.containerignore', context / '.containerignore')
        (context / '.version').write_text('dummy')
        (context / '.gitignore').write_text('dummy')
        (context / 'network').mkdir()
        for module in ('relay.py', 'mux.py', 'revisions.py'):
            shutil.copyfile(ROOT / 'network' / module, context / 'network' / module)
        for name in ('.pi/agent/auth.json', '.env', 'unknown', 'tests/sentinel', 'nested/Containerfile',
                     'network/proxy.py', 'network/bin/hull-egress-guard', 'network/unknown/revisions.py',
                     'nested/network/relay.py'):
            path = context / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('DUMMY-NOT-A-CREDENTIAL')
        (context / 'Containerfile').write_text(
            f'FROM {IMAGE}\n'
            'COPY . /context\n'
            'RUN test "$(find /context -type f | wc -l)" = 6 && '
            'test -f /context/Containerfile && test -f /context/.containerignore && '
            'test -f /context/.version && test -f /context/network/relay.py && '
            'test -f /context/network/mux.py && test -f /context/network/revisions.py && '
            'test ! -e /context/network/bin && test ! -e /context/network/unknown && '
            '{ out=$(python3 /context/network/relay.py 2>&1); test $? = 1; } && '
            'test "$out" = "relay requires an absolute application path"\n'
        )
        iid = self.base / 'image-id'

        def remove():
            if iid.exists():
                self.engine('rmi', '--force', iid.read_text().strip())

        self.addCleanup(remove)
        result = self.engine('build', '--pull=never', '--iidfile', str(iid),
                             '--file', str(context / 'Containerfile'), str(context), timeout=180)
        self.assert_success(result)

    def test_home_layout_tools_and_isolated_state(self):
        (self.project / 'fd-workspace-fixture.txt').write_text('fd fixture\n')
        result = self.piped("""set -e
for tool in pi podman bash bwrap bzip2 curl diff fd file find gawk git grep jq less nano patch ps python3 rg sed tar unzip xz zip; do
    command -v "$tool" >/dev/null || { echo "MISSING $tool"; exit 3; }
done
fd --version
found=$(fd --type f '^fd-workspace-fixture\.txt$' .)
test "${found#./}" = fd-workspace-fixture.txt
# OpenSpec is an operator toolchain, never part of the image.
if command -v openspec >/dev/null; then
    echo "Unexpected tool in the image: openspec" >&2
    exit 3
fi
echo LAYOUT_OK
""")
        self.assert_success(result)
        self.assertIn('LAYOUT_OK', result.stdout)


if __name__ == '__main__':
    unittest.main()
