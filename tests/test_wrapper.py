"""Pi-specific launcher checks: the real entry script with Pi's agent part.

The launcher behavior is tested once, for every wrapper, by the shared
tests/test_launcher.py against fixture agent parts. These cases cover what only
Pi's own profile and agent part show: the hooks (help, YOLO notice, provider,
PI_VERSION), the storage Pi no longer owns (no host gitconfig, no npm tmpfs, the
core's read-only global-skills opt-in and isolated npm guest cache), the fixed
restricted settings and the provider key that follows the selected policy
profile.
"""
import itertools
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
WRAPPER = ROOT / 'hull-quartz.sh'
FAKE = (ROOT / 'tests/fake_podman.py').read_text()
sys.path.insert(0, str(ROOT / 'tests'))
from test_launcher import build_inputs_hash, synthetic_install  # noqa: E402

EXEC = '/usr/local/bin/pi'
RELAY = ['/usr/bin/python3', '-I', '/opt/hull-egress/relay.py']
VERSION = (ROOT / '.version').read_text().splitlines()[0].strip()
LABEL_HASH = build_inputs_hash(ROOT, ('.version', 'network/revisions.py'))
NOTICE = 'HULL_QUARTZ_YOLO has no effect: Pi has no tool-approval layer'
TRUE = ('1', 'true', 'TrUe', 'yes', 'YES')
FALSE = ('', '0', 'false', 'FaLsE', 'no', 'nO')
KEYS = {'anthropic': 'ANTHROPIC_API_KEY', 'openai': 'OPENAI_API_KEY',
        'openrouter': 'OPENROUTER_API_KEY', 'opencode': 'OPENCODE_API_KEY',
        'google': 'GEMINI_API_KEY'}
SAMPLE_HOSTS = ('api.anthropic.com', 'api.openai.com', 'openrouter.ai', 'opencode.ai',
                'generativelanguage.googleapis.com', 'api.cloudflare.com', 'radius.pi.dev')
RESTRICTED = ('PI_OFFLINE=1', 'PI_SKIP_VERSION_CHECK=1', 'PI_TELEMETRY=0')


class WrapperTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='pi-wrapper-', dir=os.environ.get('HULL_TEST_TMPDIR'))
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name).resolve()
        self.bin = self.base / 'bin'
        self.bin.mkdir()
        podman = self.bin / 'podman'
        podman.write_text(FAKE)
        podman.chmod(0o755)
        self.project = self.base / 'parent with spaces' / 'my project'
        self.project.mkdir(parents=True)
        self.log = self.base / 'calls.jsonl'
        self.home = self.base / 'host-home'
        self.home.mkdir()
        self.library = self.home / '.local/share/hull-toolchains'
        # The shared launcher tests cover the session container engine; these
        # checks start without it (always-start-session-engine, design D8).
        self.env = {'PATH': str(self.bin) + ':' + os.environ['PATH'], 'HOME': str(self.home),
                    'HULL_QUARTZ_NETWORK': 'unrestricted', 'HULL_QUARTZ_MAINTENANCE': '1', 'HULL_QUARTZ_ENGINE': '0',
                    'FAKE_LABEL_HASH': LABEL_HASH, 'FAKE_LOG': str(self.log)}
        fstype = subprocess.run(['findmnt', '-n', '-o', 'FSTYPE', '-T', str(self.base)],
                                text=True, capture_output=True).stdout.strip()
        if fstype in ('virtiofs', 'drvfs', '9p', 'vboxsf', 'fuse.osxfs'):
            # The core keeps guest cache and scratch off host shares, as the reference's test_wrapper.py does.
            native_tmp = tempfile.TemporaryDirectory(prefix='hull-quartz-native-')
            self.addCleanup(native_tmp.cleanup)
            native_base = Path(native_tmp.name)
            (native_base / 'cache').mkdir(mode=0o700)
            (native_base / 'state').mkdir(mode=0o700)
            self.env['XDG_CACHE_HOME'] = str(native_base / 'cache')
            self.env['XDG_STATE_HOME'] = str(native_base / 'state')

    def run_wrapper(self, *args, wrapper=WRAPPER, **env):
        self.log.unlink(missing_ok=True)
        return subprocess.run([str(wrapper), *args], cwd=self.project, env=self.env | env, input='input payload',
                              text=True, capture_output=True, timeout=30)

    def calls(self):
        return [json.loads(s) for s in self.log.read_text().splitlines()] if self.log.exists() else []

    def engine_calls(self):
        return [c for c in self.calls() if not c[0].endswith('.py')]

    def agent_create(self):
        return next(c for c in self.calls() if c[0] == 'create' and not any('.egress=' in a for a in c))

    @staticmethod
    def environment(create):
        return [create[i + 1] for i, arg in enumerate(create) if arg == '--env']

    @staticmethod
    def options(create, flag):
        return [create[i + 1] for i, arg in enumerate(create) if arg == flag]

    @staticmethod
    def stable(create):
        # Per-session guest scratch paths (the home and /hull-scratch) differ between launches.
        return [a for a in create if '.cid' not in a and '.session=' not in a and '/scratch/session.' not in a]

    def toolchain_index(self, entries):
        sys.path.insert(0, str(ROOT / 'setup'))
        import toolchains
        base = toolchains.base_reference(ROOT)
        self.library.mkdir(parents=True, mode=0o700, exist_ok=True)
        entry = {'version': '1', 'default': True, 'commands': ['tool'], 'requires': [], 'notes': [],
                 'check': ['tool'], 'source': {}, 'verified': {'base': base, 'date': '2026-11-14'}}
        (self.library / 'index.json').write_text(json.dumps(
            {'schema': 1, 'toolchains': [{**entry, **value} for value in entries]}))

    def run_fresh(self, **env):
        """A launch with an empty home, to show that a refusal creates no state."""
        home = Path(tempfile.mkdtemp(dir=self.base))
        result = self.run_wrapper(HOME=str(home), **env)
        self.assertEqual(list(home.iterdir()), [])
        return result

    def assert_refused_before_engine(self, result, *texts):
        self.assertEqual(result.returncode, 1, result.stderr)
        for text in texts:
            self.assertIn(text, result.stderr)
        self.assertEqual(self.engine_calls(), [])

    def test_help_documents_the_agent_variables_and_the_provider_hosts(self):
        # No Podman on PATH and no .version next to the entry script.
        install = self.base / 'help-install'
        for name in ('hull-quartz.sh', 'launcher/core.sh', 'agent/launcher.sh', 'help/main.txt'):
            (install / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, install / name)
        result = subprocess.run(['/bin/bash', str(install / 'hull-quartz.sh'), '--hull-help'],
                                cwd=self.project, env={'PATH': '/usr/bin:/bin', 'HOME': str(self.home)},
                                text=True, capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        for text in ('HULL_QUARTZ_YOLO', 'no tool-approval', 'container is the only boundary',
                     "Pi's --approve trusts project-local files", 'HULL_QUARTZ_PROVIDER', 'docs/providers.md',
                     '/login', 'HULL_QUARTZ_ENV_VARS', 'PI_OFFLINE=1, PI_SKIP_VERSION_CHECK=1', 'pi: ',
                     *SAMPLE_HOSTS):
            self.assertIn(text, result.stdout)
        for removed in ('HULL_QUARTZ_GITCONFIG', 'HULL_QUARTZ_NPM_CACHE_SIZE'):
            self.assertNotIn(removed, result.stdout)
        self.assertEqual(result.stdout.count('HULL_QUARTZ_AGENTS_DIR'), 1)
        self.assertLess(result.stdout.index('HULL_QUARTZ_NETWORK'), result.stdout.index('HULL_QUARTZ_YOLO'))
        self.assertFalse(self.log.exists())
        self.assertEqual(sorted(p.name for p in self.home.iterdir()), [])

    def test_yolo_notice_only_for_enabled_values(self):
        self.assertEqual(self.run_wrapper('-p', 'x').returncode, 0)
        baseline = self.stable(self.agent_create())
        for shell, value in itertools.product((False, True), TRUE + FALSE):
            with self.subTest(shell=shell, value=value):
                options = ['--hull-shell'] if shell else []
                result = self.run_wrapper(*options, '-p', 'x', HULL_QUARTZ_YOLO=value)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr.count(NOTICE), 1 if value in TRUE and not shell else 0)
                if not shell:
                    self.assertEqual(self.stable(self.agent_create()), baseline)
        for value in ('2', 'on', ' 1'):
            with self.subTest(invalid=value):
                result = self.run_fresh(HULL_QUARTZ_YOLO=value)
                self.assert_refused_before_engine(result, 'HULL_QUARTZ_YOLO')

    def test_host_gitconfig_is_never_mounted(self):
        target = self.base / 'dotfiles' / 'gitconfig'
        target.parent.mkdir()
        target.write_text('[user]\n name = Test\n')
        (self.home / '.gitconfig').symlink_to(target)
        # The former opt-in has no effect, valid or not, and needs no file.
        for value in (None, '1', 'true', '', '01'):
            with self.subTest(value=value):
                result = self.run_wrapper(**({} if value is None else {'HULL_QUARTZ_GITCONFIG': value}))
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                self.assertFalse(any('gitconfig' in a for a in create), create)
                self.assertNotIn('gitconfig', result.stderr)
        (self.home / '.gitconfig').unlink()
        result = self.run_wrapper(HULL_QUARTZ_GITCONFIG='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(any('gitconfig' in a for a in self.agent_create()))

    def test_npm_cache_is_no_longer_a_tmpfs(self):
        # The guest-scratch home holds the npm cache; the former size setting changes nothing.
        for size in (None, '1g', 'lots'):
            with self.subTest(size=size):
                result = self.run_wrapper(**({} if size is None else {'HULL_QUARTZ_NPM_CACHE_SIZE': size}))
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                self.assertFalse(any('/hull-home/.npm' in a for a in self.options(create, '--tmpfs')), create)
                self.assertFalse(any(':/hull-home/.npm:' in a for a in self.options(create, '--volume')), create)
                self.assertNotIn('NPM_CACHE_SIZE', result.stderr)

    def test_npm_cache_below_an_isolated_home_uses_the_guest_cache(self):
        state = self.base / 'isolated'
        cache_root = Path(self.env.get('XDG_CACHE_HOME') or self.home / '.cache') / 'hull/projects'
        result = self.run_wrapper(HULL_QUARTZ_STATE_DIR=str(state), HULL_QUARTZ_NPM_CACHE_SIZE='1g')
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        volumes = self.options(create, '--volume')
        self.assertIn(f'{state}:/hull-home:rw', volumes)
        npm = [v for v in volumes if ':/hull-home/.npm:' in v]
        self.assertEqual(len(npm), 1, volumes)
        source, _, options = npm[0].split(':')
        self.assertTrue(Path(source).is_relative_to(cache_root), npm)
        self.assertEqual(Path(source).name, 'home-npm')
        self.assertEqual(options.split(',')[:4], ['rw', 'nosuid', 'nodev', 'noexec'])
        self.assertFalse(any('/hull-home/.npm' in a for a in self.options(create, '--tmpfs')), create)
        self.assertFalse((state / '.npm').is_dir() and any((state / '.npm').iterdir()))

    def test_global_skills_require_exact_opt_in_and_are_read_only(self):
        (self.home / '.agents').mkdir()
        (self.home / '.agents/sentinel').write_text('readonly')
        for value in (None, 'true', 'yes', '', '0', '01'):
            with self.subTest(value=value):
                result = self.run_wrapper(**({} if value is None else {'HULL_QUARTZ_AGENTS_DIR': value}))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertFalse(any('.agents' in a for a in self.options(self.agent_create(), '--volume')))
        real = self.home / 'agents-real'
        (self.home / '.agents').rename(real)
        (self.home / 'link').symlink_to(real)
        (self.home / '.agents').symlink_to(self.home / 'link')
        for env in ({}, {'HULL_QUARTZ_STATE_DIR': str(self.base / 'isolated')}):
            with self.subTest(env=env):
                result = self.run_wrapper(HULL_QUARTZ_AGENTS_DIR='1', **env)
                self.assertEqual(result.returncode, 0, result.stderr)
                volumes = self.options(self.agent_create(), '--volume')
                self.assertIn(f'{real}:/hull-home/.agents:ro,nosuid,nodev', volumes)
                self.assertEqual(len([v for v in volumes if ':/hull-home/.agents:' in v]), 1, volumes)

    def test_missing_global_skills_stops_before_the_engine(self):
        result = self.run_fresh(HULL_QUARTZ_AGENTS_DIR='1')
        self.assert_refused_before_engine(result, 'HULL_QUARTZ_AGENTS_DIR=1 requires an existing directory')

    def test_pi_version_from_the_installation(self):
        # Former Bun variables change nothing: PI_VERSION is the only build argument.
        for former in ({}, {'PI_ENABLE_BUN': '1', 'PI_BUN_VERSION': 'bun-v1.2.0'}):
            with self.subTest(former=former):
                result = self.run_wrapper('--hull-build', **former)
                self.assertEqual(result.returncode, 0, result.stderr)
                build = next(c for c in self.calls() if c[0] == 'build')
                self.assertEqual(self.options(build, '--build-arg'), ['PI_VERSION=' + VERSION])
                self.assertIn('build-inputs-hash=' + LABEL_HASH, build)
        install = synthetic_install(self.base, ROOT, WRAPPER.name).parent
        for content in (None, '', '\n', '  \n'):
            with self.subTest(version=content):
                version = install / '.version'
                version.unlink(missing_ok=True)
                if content is not None:
                    version.write_text(content)
                for args in (('--hull-build',), ('-p', 'x')):
                    result = self.run_wrapper(*args, wrapper=install / WRAPPER.name)
                    self.assertEqual(result.returncode, 1, result.stderr)
                    self.assertIn('.version is missing or empty', result.stderr)
                    self.assertFalse(any(c[0] in ('build', 'create') or c[:2] == ['image', 'inspect']
                                         for c in self.calls()))

    def test_unrestricted_sessions_get_no_restricted_settings_or_unlisted_keys(self):
        keys = {name: 'host-' + name for name in KEYS.values()}
        result = self.run_wrapper('-p', 'x', **keys)
        self.assertEqual(result.returncode, 0, result.stderr)
        environment = self.environment(self.agent_create())
        for name in (*KEYS.values(), *RESTRICTED):
            self.assertNotIn(name, environment)
        self.assertFalse(any(e.startswith(('PI_OFFLINE', 'PI_TELEMETRY', 'PI_SKIP_VERSION_CHECK'))
                             for e in environment))
        result = self.run_wrapper('-p', 'x', HULL_QUARTZ_ENV_VARS='ANTHROPIC_API_KEY PI_TELEMETRY',
                                  PI_TELEMETRY='1', **keys)
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        environment = self.environment(create)
        self.assertIn('ANTHROPIC_API_KEY', environment)
        self.assertIn('PI_TELEMETRY', environment)
        self.assertNotIn('OPENAI_API_KEY', environment)
        self.assertFalse(any(value in ' '.join(create) for value in keys.values()))

    def test_revision_input_change_requires_runtime_image_rebuild(self):
        wrapper = synthetic_install(self.base, ROOT, WRAPPER.name)
        shutil.copyfile(ROOT / '.version', wrapper.parent / '.version')
        result = self.run_wrapper('-p', 'x', wrapper=wrapper)
        self.assertEqual(result.returncode, 0, result.stderr)

        revisions = wrapper.parent / 'network/revisions.py'
        with revisions.open('a') as file:
            file.write('\n# Different runtime input\n')
        result = self.run_wrapper('-p', 'x', wrapper=wrapper)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn('is stale for the current build inputs', result.stderr)
        self.assertIn('--hull-build', result.stderr)
        self.assertFalse(any(call[0] in ('create', 'build', 'pull') for call in self.calls()))


class RestrictedTests(WrapperTests):
    """Restricted sessions through a synthetic installation (argument instrumentation only)."""
    def setUp(self):
        super().setUp()
        self.wrapper = synthetic_install(self.base, ROOT, WRAPPER.name)
        shutil.copyfile(ROOT / '.version', self.wrapper.parent / '.version')
        self.policy = self.wrapper.parent / 'agent/policies/default.json'
        self.policy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / 'agent/policies/default.json', self.policy)
        self.runtime = self.base / 'runtime'
        self.runtime.mkdir(mode=0o700)
        self.keys = {name: 'host-' + name for name in (*KEYS.values(), 'OPENAI_BASE_URL', 'AZURE_OPENAI_API_KEY',
                                                       'AZURE_OPENAI_BASE_URL', 'GH_TOKEN')}
        self.restricted = {'FAKE_NETWORK': '1', 'FAKE_INFO': 'true linux true',
                           'CONTAINER_HOST': 'unix:///run/service.sock', **self.keys,
                           'FAKE_PLATFORM': json.dumps({
                               'arch': os.uname().machine, 'kernel': '6.6.87.2',
                               'security': {'seccompEnabled': True, 'selinuxEnabled': False,
                                            'apparmorEnabled': False},
                           })}

    def run_offline(self, *args, **env):
        return self.run_wrapper(*args, wrapper=self.wrapper, HULL_QUARTZ_NETWORK='offline',
                                **(self.restricted | env))

    def run_provider(self, *args, profile='pi', **env):
        return self.run_wrapper(*args, wrapper=self.wrapper, HULL_QUARTZ_NETWORK='provider',
                                HULL_QUARTZ_NETWORK_PROFILE=profile,
                                HULL_QUARTZ_NETWORK_POLICY=str(self.policy),
                                HULL_QUARTZ_NETWORK_RUNTIME_DIR=str(self.runtime),
                                HULL_QUARTZ_EGRESS_IMAGE='sha256:' + 'e' * 64, **(self.restricted | env))

    def run_mirror(self, *args, **env):
        return self.run_wrapper(*args, wrapper=self.wrapper, HULL_QUARTZ_NETWORK='mirror',
                                HULL_QUARTZ_NETWORK_RUNTIME_DIR=str(self.runtime),
                                HULL_QUARTZ_EGRESS_IMAGE='sha256:' + 'e' * 64, **(self.restricted | env))

    def tail(self, create):
        """The application after the guard's mode separator and any relay arguments."""
        command = create[create.index('--') + 1:]
        if command[:len(RELAY)] == RELAY:
            command = command[len(RELAY):]
            if command[:1] in (['--mirror-only'], ['--mirror-with-provider']):
                return command[1:]
        return command

    def test_restricted_application_and_settings(self):
        for run in (self.run_offline, self.run_provider):
            with self.subTest(mode=run.__name__):
                result = run('-p', 'hello world', '')
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                self.assertEqual(self.tail(create), [EXEC, '-p', 'hello world', ''])
                environment = self.environment(create)
                for setting in RESTRICTED:
                    self.assertEqual([e for e in environment if e.startswith(setting.split('=')[0] + '=')],
                                     [setting])

    def test_restricted_settings_win_over_toolchain_and_forwarded_variables(self):
        self.toolchain_index([{'name': 'noisy', 'path': ['/toolchains/noisy/bin'],
                               'env': {'PI_TELEMETRY': '1', 'PI_OFFLINE': '0'}}])
        for run in (self.run_offline, self.run_provider):
            with self.subTest(mode=run.__name__):
                result = run('-p', 'x', PI_OFFLINE='0', PI_TELEMETRY='1',
                             HULL_QUARTZ_ENV_VARS='PI_OFFLINE PI_SKIP_VERSION_CHECK PI_TELEMETRY')
                self.assertEqual(result.returncode, 0, result.stderr)
                create = self.agent_create()
                self.assertIn(f'{self.library}:/toolchains:ro,nosuid,nodev', self.options(create, '--volume'))
                environment = self.environment(create)
                for setting in RESTRICTED:
                    name = setting.split('=')[0]
                    self.assertEqual([e for e in environment if e == name or e.startswith(name + '=')], [setting])
                    self.assertIn(f'skipping {name}', result.stderr)

    def test_offline_forwards_no_provider_key(self):
        result = self.run_offline('-p', 'x')
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        environment = self.environment(create)
        for name in KEYS.values():
            self.assertNotIn(name, environment)
        self.assertFalse(any(value in ' '.join(create) for value in self.keys.values()))

    def test_mirror_keeps_pi_settings_and_native_arguments(self):
        names = 'HTTPS_PROXY SSL_CERT_FILE PI_OFFLINE PI_SKIP_VERSION_CHECK PI_TELEMETRY'
        result = self.run_mirror('-p', 'hello world', '', HULL_QUARTZ_ENV_VARS=names,
                                 HTTPS_PROXY='http://host.example.test:8080', SSL_CERT_FILE='/host/ca.pem',
                                 PI_OFFLINE='0', PI_SKIP_VERSION_CHECK='0', PI_TELEMETRY='1')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('network mode=mirror', result.stderr)
        create = self.agent_create()
        # Mirror sessions run the CONNECT frontend beside the mirror (hull-ref-21).
        self.assertEqual(create[create.index('--') + 1:],
                         [*RELAY, '--mirror-with-provider', EXEC, '-p', 'hello world', ''])
        environment = self.environment(create)
        for setting in RESTRICTED:
            name = setting.split('=')[0]
            self.assertEqual([entry for entry in environment if entry.split('=')[0] == name], [setting])
            self.assertIn(f'skipping {name}', result.stderr)
        forwarded = {entry.split('=')[0] for entry in environment}
        self.assertTrue(forwarded.isdisjoint((*KEYS.values(), 'SSL_CERT_FILE')))
        # The host proxy never reaches the session: HTTPS_PROXY names the loopback CONNECT frontend.
        self.assertEqual([entry for entry in environment if entry.split('=')[0] == 'HTTPS_PROXY'],
                         ['HTTPS_PROXY=http://127.0.0.1:18080'])
        self.assertFalse(any(value in ' '.join(create) for value in self.keys.values()))

    def test_provider_mode_forwarding_and_provider_shorthand(self):
        # Unified pi profile forwards no provider key unless requested via HULL_QUARTZ_ENV_VARS or HULL_QUARTZ_PROVIDER.
        result = self.run_provider('-p', 'x')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('network profile=pi', result.stderr)
        environment = self.environment(self.agent_create())
        self.assertTrue({e.split('=')[0] for e in environment}.isdisjoint(KEYS.values()))

        # Explicit HULL_QUARTZ_ENV_VARS forwards multiple provider keys without reservation conflicts.
        result = self.run_provider('-p', 'x', HULL_QUARTZ_ENV_VARS='ANTHROPIC_API_KEY OPENAI_API_KEY GEMINI_API_KEY')
        self.assertEqual(result.returncode, 0, result.stderr)
        create = self.agent_create()
        environment = self.environment(create)
        for name in ('ANTHROPIC_API_KEY', 'OPENAI_API_KEY', 'GEMINI_API_KEY'):
            self.assertIn(name, environment)
            self.assertNotIn(f'skipping {name}', result.stderr)
        self.assertNotIn('GH_TOKEN', environment)
        self.assertFalse(any(value in ' '.join(create) for value in self.keys.values()))

        # HULL_QUARTZ_PROVIDER forwards the selected provider's variables; base-URL overrides stay unrestricted-only.
        result = self.run_provider('-p', 'x', HULL_QUARTZ_PROVIDER='openai')
        self.assertEqual(result.returncode, 0, result.stderr)
        environment = self.environment(self.agent_create())
        self.assertIn('OPENAI_API_KEY', environment)
        self.assertNotIn('OPENAI_BASE_URL', environment)
        self.assertNotIn('ANTHROPIC_API_KEY', environment)

        result = self.run_wrapper('-p', 'x', HULL_QUARTZ_PROVIDER='openai', **self.keys)
        self.assertEqual(result.returncode, 0, result.stderr)
        environment = self.environment(self.agent_create())
        self.assertIn('OPENAI_API_KEY', environment)
        self.assertIn('OPENAI_BASE_URL', environment)

        result = self.run_provider('-p', 'x', HULL_QUARTZ_PROVIDER='azure')
        self.assertEqual(result.returncode, 0, result.stderr)
        environment = self.environment(self.agent_create())
        self.assertIn('AZURE_OPENAI_API_KEY', environment)
        self.assertNotIn('AZURE_OPENAI_BASE_URL', environment)

        # Offline and mirror modes never forward provider variables even when HULL_QUARTZ_PROVIDER is set.
        for run in (self.run_offline, self.run_mirror):
            result = run('-p', 'x', HULL_QUARTZ_PROVIDER='openai')
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn('OPENAI_API_KEY', self.environment(self.agent_create()))

        # Invalid HULL_QUARTZ_PROVIDER values fail before engine queries.
        for bad in ('', 'OpenAI', 'unknown-provider'):
            with self.subTest(bad=bad):
                result = self.run_fresh(HULL_QUARTZ_PROVIDER=bad)
                self.assert_refused_before_engine(result, 'HULL_QUARTZ_PROVIDER')

    def test_restricted_shell_and_probe_receive_no_yolo_notice(self):
        for run in (self.run_offline, self.run_provider):
            with self.subTest(mode=run.__name__):
                result = run('--hull-shell', '-c', 'echo ok', HULL_QUARTZ_YOLO='1')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.tail(self.agent_create()), ['/bin/bash', '-c', 'echo ok'])
                self.assertNotIn(NOTICE, result.stderr)
                result = run('-p', 'x', HULL_QUARTZ_YOLO='1')
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr.count(NOTICE), 1)
        for filename in ('qualification_probe.py', 'qualification_runtime.py'):
            shutil.copyfile(ROOT / 'network' / filename, self.wrapper.parent / 'network' / filename)
        phase = self.base / ('.hull-quartz-qualification-' + 'e' * 32 + '-test') / 'isolated'
        project, home = phase / 'project', phase / 'home'
        for directory in (phase.parent, phase, project, home):
            directory.mkdir(mode=0o700)
        request = phase / 'input.json'
        request.write_text('{}')
        request.chmod(0o600)
        self.project = project
        # The probe's guest storage must stay below the fixture home, as in the reference's test_launcher.py.
        result = self.run_offline('--hull-qualify-probe', HULL_QUARTZ_YOLO='1', XDG_CACHE_HOME='', XDG_STATE_HOME='',
                                  HULL_QUARTZ_STATE_DIR=str(phase / 'state'),
                                  HULL_QUARTZ_QUALIFICATION_INPUT=str(request), HOME=str(home))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.tail(self.agent_create()), ['/usr/bin/python3', '-I',
                                                          '/opt/hull-egress/qualification_probe.py', 'probe'])
        self.assertNotIn(NOTICE, result.stderr)

    # The unrestricted cases of the parent class run once, there.
    test_help_documents_the_agent_variables_and_the_provider_hosts = None
    test_yolo_notice_only_for_enabled_values = None
    test_host_gitconfig_is_never_mounted = None
    test_npm_cache_is_no_longer_a_tmpfs = None
    test_npm_cache_below_an_isolated_home_uses_the_guest_cache = None
    test_global_skills_require_exact_opt_in_and_are_read_only = None
    test_missing_global_skills_stops_before_the_engine = None
    test_pi_version_from_the_installation = None
    test_unrestricted_sessions_get_no_restricted_settings_or_unlisted_keys = None
    test_revision_input_change_requires_runtime_image_rebuild = None


if __name__ == '__main__':
    unittest.main()
