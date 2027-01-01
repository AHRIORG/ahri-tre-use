"""One cooperative route to a registered native Client. No credentials or authority here."""
from contextlib import contextmanager
import fcntl
import json
import os
from pathlib import Path
import re
import secrets
import signal
import stat
import subprocess
import sys
import tempfile
from uuid import UUID


ROOT = Path.home() / '.config/ahri-tre-use'
CREDENTIAL = Path('/run/ahri-tre/client/credential')


class Refusal(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Refusal(message)


def uuid(value):
    parsed = UUID(value)
    require(parsed.int and str(parsed) == value, 'Invalid native identity.')
    return value


class Route:
    """Journal before lifecycle mutations; never treat a saved route as live evidence."""
    def __init__(self, inventory):
        self.directory = ROOT / 'workspace'
        self.directory.mkdir(mode=0o700, exist_ok=True)
        self.lock = os.open(self.directory, os.O_DIRECTORY | os.O_NOFOLLOW | os.O_RDONLY)
        info = os.fstat(self.lock)
        require(info.st_uid == os.getuid() and not info.st_mode & 0o077, 'Expected private workspace state.')
        fcntl.flock(self.lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        self.path = self.directory / 'connection.json'
        self.inventory = inventory
        self.target = {k: inventory[k] for k in ('name', 'deployment_id', 'client')}
        package = Path(inventory['client']['root'])
        require(package.resolve(strict=True) == package, 'Use the registered physical Client root.')
        info = package.stat()
        self.target['installation'] = [info.st_dev, info.st_ino]
        self.saved = None
        if os.path.lexists(self.path):
            info = self.path.lstat()
            require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and not info.st_mode & 0o077,
                    'Expected private connection record.')
            self.saved = json.loads(self.path.read_bytes())
            require(self.saved['target'] == self.target,
                    'Another target or Client is recorded. Restore its settings and disconnect first.')

            if 'ref' in self.saved:
                ref = self.saved['ref']
                require(ref == dict(deployment_id=inventory['deployment_id'], runtime_login_id=uuid(self.saved['login']),
                                    session_id=uuid(ref['session_id'])), 'Invalid saved Session identity.')

    def save(self, phase, **fields):
        self.saved.update(phase=phase, **fields)
        fd, tmp = tempfile.mkstemp(dir=self.directory)
        try:
            with os.fdopen(fd, 'w') as out:
                json.dump(self.saved, out)
                out.flush()
                os.fsync(out.fileno())
            os.replace(tmp, self.path)
            os.fsync(self.lock)
        finally:
            Path(tmp).unlink(missing_ok=True)

    def clear(self):
        self.path.unlink()
        os.fsync(self.lock)

    def selection(self, key, profile):
        for store in self.inventory['datastores'] or []:
            if store['key'] == key and profile in store['execution_profiles']:
                return dict(datastore_key=key, datastore_id=uuid(store['id']), execution_profile=profile)
        raise Refusal('Check configured Datastore and Execution profile.')


class Workspace:
    def __init__(self, route):
        self.route = route
        target = route.target
        package = Path(target['client']['root'])
        config = ROOT / 'deployments' / target['name'] / 'client.toml'
        self.command = [str(package / 'bin/ahri-tre'), '--config', str(config)]
        os.environ['AHRI_TRE_PREFIX'] = str(package)

    def control(self, *args, login=False, selector=False):
        # Only control messages are captured. Login's prompt goes to the original tty.
        flags = self.flags() if selector else []
        p = subprocess.run([*self.command, *flags, *args, '--format', 'json'],
                           stdin=None if login else subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=None if login else subprocess.DEVNULL, start_new_session=args == ('daemon', 'start'))
        label = ' '.join(args[:2])
        try:
            reply = json.loads(p.stdout)
        except ValueError:
            raise Refusal(f'{label}: no valid native result; check state before retrying.') from None
        if p.returncode or reply.get('ok') is not True:
            error = reply.get('error') or {}
            code = error.get('code') or error.get('error_type') or 'unknown'
            if not isinstance(code, str) or not re.fullmatch('[a-z_]{1,64}', code):
                code = 'unknown'
            raise Refusal(f'{label} failed ({code}); check native state before retrying.')
        expected = label.replace(' ', '.').replace('-', '_')
        require(reply.get('kind', reply.get('command')) == expected and isinstance(reply.get('data'), dict),
                f'{label}: unexpected native envelope.')
        return reply

    def selector(self):
        return json.dumps({'ref': self.route.saved['ref']}, separators=(',', ':'))

    def flags(self):
        return ['--non-interactive', '--session', self.selector()]

    def check_login(self, original=None):
        status = self.control('auth', 'status')['data']
        require(status['deployment_id'] == self.route.target['deployment_id'] and
                status['runtime_login_id'] == self.route.saved['login'], 'Runtime login changed.')
        if original:
            require(all(status[k] and status[k] == original[k] for k in ('issuer', 'subject', 'deployment_id')),
                    'Authenticated identity mismatch.')

    def daemon(self, started=None, allow_stopped=False):
        status = self.control('daemon', 'status')['data']
        if allow_stopped and status['running'] is False:
            return
        require(status['running'] is True and status['status'] == 'running', 'Daemon not running.')
        # Status has no PID. Pin the socket instance returned by the successful start.
        path = Path(status['socket']['path'])
        info = path.lstat()
        require(path.is_absolute() and stat.S_ISSOCK(info.st_mode) and info.st_uid == os.getuid(),
                'Unexpected daemon socket.')
        identity = [str(path), info.st_dev, info.st_ino, info.st_ctime_ns]
        if started is not None:
            require(started['action'] == 'started' and started['socket']['path'] == str(path),
                    'Daemon ownership unconfirmed.')
            self.route.save('started', daemon=identity)
        else:
            require(identity == self.route.saved['daemon'], 'Daemon changed; check ownership.')

    def idle(self):
        status = self.control('daemon', 'status')['data']
        if self.route.saved and 'daemon' in self.route.saved:
            require(status['socket']['path'] == self.route.saved['daemon'][0], 'Native configuration changed.')
        require(status['running'] is False and status['status'] == 'stopped' and not os.path.lexists(CREDENTIAL),
                'Host Client not idle. Check the existing login and daemon with their owner.')

    def verify(self, actual):
        saved = self.route.saved
        require(actual['availability'] == 'live' and actual['session'] == saved['ref'] and
                all(actual.get(k) == v for k, v in saved['selection'].items()),
                'Session unavailable or target changed.')

    def status(self):
        saved = self.route.saved
        require(saved and saved['phase'] == 'ready', 'No ready connection. Check setup or disconnect.')
        selection = saved['selection']
        require(selection == self.route.selection(selection['datastore_key'], selection['execution_profile']),
                'Datastore identity changed.')
        self.check_login()
        self.daemon()
        reply = self.control('session', 'status', selector=True)
        self.verify(reply['data']['session'])
        return reply

    def close_opening(self):
        saved = self.route.saved
        self.daemon()
        sessions = self.control('session', 'list')['data']['sessions']
        require(isinstance(sessions, list), 'Cannot verify Session inventory.')
        if not sessions:
            return  # Already closed, or no opening made under this login.
        require(len(sessions) == 1 and saved.get('ref') and sessions[0]['session'] == saved['ref'],
                'Client shared or opening unknown. Inspect native session list; no blanket cleanup.')
        require(saved['phase'] != 'closing', 'Close outcome unknown. Reconcile the opening before retrying.')
        self.verify(sessions[0])
        self.route.save('closing')
        closed = self.control('session', 'close', self.selector())['data']['session']
        require(closed['session'] == saved['ref'] and closed['availability'] == 'closed',
                'Exact close unconfirmed.')
        require(self.control('session', 'list')['data']['sessions'] == [], 'Client shared. Check remaining Sessions.')

    def stop(self):
        require(not os.path.lexists(CREDENTIAL), 'Login still present; check ownership.')
        if 'daemon' in self.route.saved:
            self.daemon()
            self.control('daemon', 'stop')
        self.idle()

    def disconnect(self, args):
        route = self.route
        saved = route.saved
        require(saved, 'No managed connection. Check native status separately.')
        if args == ['--forget']:
            self.idle()
            route.clear()
            raise Refusal('Removed idle local record only. Remote cleanup unconfirmed.')
        require(not args, 'Expected disconnect NAME [--forget].')
        require(saved['phase'] in ('authenticated', 'started', 'opening', 'opened', 'ready', 'closing'),
                'Previous operation unconfirmed. Inspect native state; reconcile before cleanup.')
        self.check_login()
        if saved['phase'] != 'authenticated':
            self.close_opening()
            self.daemon()
        else:
            status = self.control('daemon', 'status')['data']
            require(status['status'] == 'stopped' and status['running'] is False, 'Unexpected daemon; check ownership.')
        self.check_login()
        route.save('logging-out')
        try:
            require(self.control('auth', 'logout')['data']['revoked'] is True, 'Revocation unconfirmed.')
        except Refusal:
            # The Client can remove the local file even on remote failure.
            # Never replay logout or mark the route clean on this path.
            if not os.path.lexists(CREDENTIAL):
                self.stop()
            raise Refusal('Runtime revocation unconfirmed. Reconcile with support before reconnecting.')
        route.save('stopping')
        self.stop()
        route.clear()
        print('Disconnected. Runtime login revoked; host Client idle. Browser sign-out is separate.')

    def execute(self, args):
        literal = args[:1] == ['--native']
        if literal:
            args = args[1:]
        require(len(args) >= 2 and args[0] == '--', 'Expected [--native] -- NATIVE_ARGS.')
        args = args[1:]
        options = {arg.partition('=')[0] for arg in args[:args.index('--') if '--' in args else None]}
        require('--config' not in options, 'The Deployment fixes --config.')
        if literal:
            require(self.route.saved, 'No managed connection. Connect first.')
            # Permit explicit lifecycle operations even after the opening has ended.
            if 'daemon' in self.route.saved:
                self.daemon(allow_stopped=True)
            flags = []
        else:
            require(not options.intersection({'--session', '--non-interactive'}),
                    'For explicit global selectors use exec NAME --native -- ...')
            self.status()
            flags = self.flags()
        # Keep both locks in the parent only: a daemon spawned by a literal call
        # must not inherit them. The native process owns all three streams.
        child = subprocess.Popen([*self.command, *flags, *args])
        for sig in (signal.SIGHUP, signal.SIGINT, signal.SIGTERM, signal.SIGQUIT):
            signal.signal(sig, lambda number, frame: child.send_signal(number))
        return child.wait()

    def connect(self, args):
        require(len(args) == 4 and args[0] == '--datastore' and args[2] == '--execution-profile',
                'Expected --datastore KEY --execution-profile PROFILE.')
        require(all(os.isatty(fd) for fd in range(3)), 'Connect in a private terminal.')
        route = self.route
        selection = route.selection(args[1], args[3])
        if route.saved is not None:
            require(route.saved['selection'] == selection, 'Disconnect the existing target first.')
            self.status()
            print('Already connected; live Session verified.')
            return
        self.idle()
        route.saved = dict(target=route.target, selection=selection)
        route.save('authenticating')
        login = self.control('auth', 'login', login=True)['data']
        require(login['deployment_id'] == route.target['deployment_id'], 'Wrong Deployment at login.')
        route.save('authenticated', login=uuid(login['runtime_login_id']))
        self.check_login(login)
        route.save('starting')
        self.daemon(self.control('daemon', 'start')['data'])
        profiles = self.control('execution-profile', 'list')['data']['execution_profiles']
        require(any(p['identifier'] == args[3] for p in profiles), 'Execution profile not published.')
        name = 'workspace-' + secrets.token_hex(8)
        route.save('opening', name=name)
        opened = self.control('session', 'open', name, '--execution-profile', args[3])
        session = opened['data']['session']
        ref = session['session']
        require(ref == dict(deployment_id=route.target['deployment_id'], runtime_login_id=route.saved['login'],
                            session_id=uuid(ref['session_id'])) and session['name'] == name, 'Unexpected opening.')
        route.save('opened', ref=ref)
        self.verify(session)
        self.verify(self.control('session', 'status', selector=True)['data']['session'])
        ping = self.control('datastore', 'ping', selector=True)
        self.verify(ping['data']['session'])
        require(ping['data']['datastore']['id'] == selection['datastore_id'] and
                all(ping['data'][k]['ready'] is True for k in ('metadata', 'lake')), 'Datastore not ready.')
        route.save('ready')
        print('Connected. Shared native Session ready; disconnect when finished.')


@contextmanager
def mac_lock():
    # Cooperate with mac_workflow, which uses the same persistent host Client.
    if sys.platform != 'darwin':
        yield
        return
    lock = ROOT / '.qualify.lock'
    try:
        lock.mkdir(mode=0o700)
    except FileExistsError:
        raise Refusal('Mac Client busy. Check the active workflow.') from None
    try:
        yield
    finally:
        lock.rmdir()


def main(operation, args):
    with os.fdopen(8) as source:
        workspace = Workspace(Route(json.load(source)))
    if operation == 'connect':
        try:
            workspace.connect(args)
        except Refusal as exc:
            if workspace.route.saved and workspace.route.saved['phase'] != 'ready':
                raise Refusal(f'{exc} Setup incomplete; cleanup unconfirmed. Inspect native state and disconnect.')
            raise
    elif operation == 'disconnect':
        workspace.disconnect(args)
    elif operation == 'exec':
        return workspace.execute(args)
    elif operation == 'session-status' and args in ([], ['--format', 'json']):
        result = workspace.status()
        print(json.dumps(result) if args else 'Shared Session live; target verified.')
    else:
        raise Refusal('Invalid workspace command.')


if __name__ == '__main__':
    try:
        with mac_lock():
            code = main(sys.argv[1], sys.argv[2:])
        # A terminating signal skips finally. Release the Mac directory lock
        # after the child has stopped, before propagating its exit status.
        if code is not None and code < 0:
            if -code not in (signal.SIGKILL, signal.SIGSTOP):
                signal.signal(-code, signal.SIG_DFL)
            os.kill(os.getpid(), -code)
        sys.exit(code)
    except Refusal as exc:
        sys.exit(str(exc))
    except BlockingIOError:
        sys.exit('Workspace busy. Wait for the active call.')
    except (OSError, ValueError, KeyError, TypeError, AttributeError, KeyboardInterrupt):
        sys.exit('Workspace check interrupted or invalid. Inspect native state; cleanup unconfirmed.')
