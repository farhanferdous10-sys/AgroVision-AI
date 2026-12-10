"""Windows desktop launcher: bundled Python/model/UI, loopback server, no terminals."""
import argparse
import ctypes
import io
import json
import logging
import multiprocessing
import os
import re
from pathlib import Path
import socket
import sys
import threading
import time
import traceback
import webbrowser

PORT = 18765
if not getattr(sys, 'frozen', False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def configure(data_dir):
    data_dir.mkdir(parents=True, exist_ok=True)
    os.environ['AGROVISION_ENV_FILE'] = str(data_dir / '.env')
    os.environ['DATABASE_URL'] = 'sqlite:///' + (data_dir / 'history.db').as_posix()
    os.environ['YOLO_CONFIG_DIR'] = str(data_dir)
    os.environ['YOLO_AUTOINSTALL'] = 'false'
    os.environ['MPLCONFIGDIR'] = str(data_dir / 'matplotlib')
    os.environ['CORS_ORIGINS'] = f'http://127.0.0.1:{PORT}'
    # GUI executables have no console streams; libraries still sometimes write to them.
    stream = open(data_dir / 'desktop.log', 'a', encoding='utf-8', buffering=1)
    if sys.stdout is None:
        sys.stdout = stream
    if sys.stderr is None:
        sys.stderr = stream
    logging.basicConfig(level=logging.INFO, handlers=[logging.StreamHandler(stream)],
                        format='%(asctime)s %(levelname)s %(message)s')


def build_app():
    from backend.main import app
    from backend.config import ROOT
    from fastapi.staticfiles import StaticFiles
    from starlette.middleware.trustedhost import TrustedHostMiddleware
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=['127.0.0.1', 'localhost'])

    @app.get('/desktop-info')
    def desktop_info():
        return {'application': 'AgroVision AI Desktop', 'version': '1.0.0'}

    # Must be last so API/evaluation routes retain precedence over static content.
    app.mount('/', StaticFiles(directory=ROOT / 'frontend/dist-desktop', html=True), name='desktop-ui')
    return app


class LocalServer:
    def __init__(self, port):
        self.port = port
        self.server = None
        self.thread = None
        self.socket = None
        self.error = None

    def start(self):
        # Reserve before importing the model, so conflicts cannot open the wrong app.
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if hasattr(socket, 'SO_EXCLUSIVEADDRUSE'):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        self.socket.bind(('127.0.0.1', self.port))
        self.port = self.socket.getsockname()[1]
        self.socket.listen(32)

        def run():
            try:
                import uvicorn
                config = uvicorn.Config(build_app(), host='127.0.0.1', port=self.port,
                                        loop='asyncio', http='h11', ws='none', workers=1,
                                        proxy_headers=False, access_log=False, log_config=None)
                self.server = uvicorn.Server(config)
                self.server.run(sockets=[self.socket])
            except BaseException:
                self.error = traceback.format_exc()
                logging.exception('Desktop backend failed')

        self.thread = threading.Thread(target=run, daemon=True, name='agrovision-server')
        self.thread.start()

    @property
    def url(self):
        return f'http://127.0.0.1:{self.port}'

    def ready(self):
        import httpx
        try:
            r = httpx.get(self.url + '/health', timeout=2, trust_env=False)
            if r.status_code == 503:
                raise RuntimeError('The model could not load. See desktop.log in the data folder.')
            return r.status_code == 200 and r.json().get('model_loaded')
        except httpx.HTTPError:
            return False

    def stop(self):
        if self.server:
            self.server.should_exit = True
        if self.thread:
            self.thread.join(timeout=10)
        if self.socket:
            self.socket.close()


def self_test(data_dir):
    """Run real frozen-executable checks; output contains no private session token."""
    server = LocalServer(0)
    checks = []
    try:
        server.start()
        for _ in range(180):
            if server.error:
                raise RuntimeError(server.error)
            if server.ready():
                break
            time.sleep(1)
        else:
            raise TimeoutError('Desktop model startup exceeded 180 seconds.')
        import httpx
        from backend.config import ROOT
        from PIL import Image
        with httpx.Client(base_url=server.url, timeout=60, trust_env=False) as client:
            assert client.get('/').status_code == 200
            html = client.get('/').text
            assets = re.findall(r'(?:src|href)="(/assets/[^\"]+)"', html)
            assert assets and all(client.get(asset).status_code == 200 for asset in assets)
            checks.append('Bundled frontend served')
            info = client.get('/model-info').json()
            assert len(info['classes']) == 7
            checks.append('Bundled model loaded; seven classes verified')
            token = client.post('/session').json()['token']
            client.headers['Authorization'] = 'Bearer ' + token
            sample = (ROOT / 'evaluation/smoke_test_tile.jpg').read_bytes()
            result = client.post('/predict', files={'file': ('leaf.jpg', sample, 'image/jpeg')})
            assert result.status_code == 201, result.text
            record = result.json()
            assert record['detections'] and record['detections'][0]['class_id'] == 6
            checks.append('Real bundled YOLO inference produced leaf-gall detection')
            assert client.get('/history').json()['total'] >= 1
            assert client.get('/analytics').json()['total_objects'] >= 1
            assert client.get('/history/' + record['id'] + '/report').status_code == 200
            checks.append('Desktop SQLite history, analytics and report work')
            assert client.delete('/history/' + record['id']).status_code == 204
            assert client.post('/predict', files={'file': ('bad.jpg', b'broken', 'image/jpeg')}).status_code == 422
            checks.append('Deletion and corrupt-image error handling work')
            buf = io.BytesIO()
            Image.new('RGB', (640, 640), 'white').save(buf, format='PNG')
            empty = client.post('/predict', files={'file': ('blank.png', buf.getvalue(), 'image/png')}, data={'threshold': '.95'}).json()
            assert empty['status'] == 'inconclusive' and not empty['detections']
            client.delete('/history/' + empty['id'])
            checks.append('Blank image remains inconclusive')
            assert client.get('/health', headers={'Host': 'untrusted.example'}).status_code == 400
            checks.append('Untrusted Host header blocked')
        result = {'passed': True, 'frozen': bool(getattr(sys, 'frozen', False)),
                  'checks': checks, 'inference_ms': record['inference_ms']}
    except BaseException:
        result = {'passed': False, 'checks': checks, 'error': traceback.format_exc()}
    finally:
        server.stop()
    (data_dir / 'self-test.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    return 0 if result['passed'] else 1


def run_gui(data_dir, smoke_seconds=0):
    import tkinter as tk
    from tkinter import messagebox
    root = tk.Tk()
    root.title('AgroVision AI')
    root.geometry('520x410')
    root.resizable(False, False)
    root.configure(bg='#f4f7ef')
    if smoke_seconds:
        root.withdraw()
    root.option_add('*Font', 'SegoeUI 10')
    status = tk.StringVar(value='Starting the leaf model. Please wait...')
    tk.Label(root, text='AgroVision AI', font=('Segoe UI', 26, 'bold'), bg='#f4f7ef', fg='#224e34').pack(pady=(27, 5))
    tk.Label(root, text='Lychee leaf health, one photo at a time.', bg='#f4f7ef', fg='#607451').pack()
    tk.Label(root, textvariable=status, wraplength=450, bg='#f4f7ef', fg='#52684b', height=3).pack(pady=(18, 6))
    server = LocalServer(PORT)

    def open_app():
        webbrowser.open(server.url)

    launch = tk.Button(root, text='Open AgroVision AI', command=open_app, state='disabled',
                       bg='#285b3a', fg='white', activebackground='#386e48', padx=30, pady=10, relief='flat')
    launch.pack(pady=5)

    def preferences():
        from backend.config import settings
        dialog = tk.Toplevel(root)
        dialog.title('AI advisor settings')
        dialog.geometry('470x290')
        dialog.resizable(False, False)
        dialog.transient(root)
        tk.Label(dialog, text='Google Gemini API key (optional)').pack(anchor='w', padx=22, pady=(20, 5))
        key = tk.Entry(dialog, width=53, show='*')
        key.insert(0, settings.gemini_api_key)
        key.pack(padx=22)
        tk.Label(dialog, text='Gemini model').pack(anchor='w', padx=22, pady=(12, 5))
        model = tk.Entry(dialog, width=53)
        model.insert(0, settings.gemini_model)
        model.pack(padx=22)
        tk.Label(dialog, text='Saved in your Windows user data folder.\nDetection works without a key. Advice needs internet access.',
                 fg='#607451', justify='left').pack(anchor='w', padx=22, pady=14)

        def save():
            model_name = model.get().strip()
            if not re.fullmatch(r'[a-zA-Z0-9._-]{1,100}', model_name):
                messagebox.showerror('Invalid model', 'Enter a Gemini model ID, such as gemini-2.5-flash.', parent=dialog)
                return
            content = 'GEMINI_API_KEY=' + json.dumps(key.get().strip()) + '\nGEMINI_MODEL=' + json.dumps(model_name) + '\n'
            temp = data_dir / '.env.tmp'
            try:
                temp.write_text(content, encoding='utf-8')
                temp.replace(data_dir / '.env')
                settings.gemini_api_key = key.get().strip()
                settings.gemini_model = model_name
                dialog.destroy()
                messagebox.showinfo('Saved', 'Advisor settings saved. No restart is needed.', parent=root)
            except OSError:
                messagebox.showerror('Could not save', 'Check that your data folder is writable.', parent=dialog)

        tk.Button(dialog, text='Save settings', command=save, padx=20).pack()
        dialog.grab_set()

    settings_button = tk.Button(root, text='AI advisor settings', command=preferences, state='disabled', relief='flat', bg='#e5ecd9', padx=22, pady=7)
    settings_button.pack(pady=6)
    tk.Button(root, text='Open data folder', command=lambda: os.startfile(data_dir), relief='flat', bg='#f4f7ef', fg='#607451').pack(pady=3)
    tk.Label(root, text='Keep this window open while using the application.\nClose it to stop the local service.', bg='#f4f7ef', fg='#78866d', font=('Segoe UI', 9)).pack(pady=12)
    started = time.monotonic()

    def poll():
        try:
            if server.error:
                raise RuntimeError('Application startup failed. Open the data folder and inspect desktop.log.')
            if server.ready():
                status.set('Ready. Your images are processed on this computer.')
                launch.configure(state='normal')
                settings_button.configure(state='normal')
                if not smoke_seconds:
                    open_app()
                else:
                    (data_dir / 'gui-smoke.json').write_text(json.dumps({
                        'ready': True, 'window': root.title(), 'open_button': launch.cget('state'),
                        'settings_button': settings_button.cget('state')}))
                    root.after(int(smoke_seconds * 1000), close)
                return
            if time.monotonic() - started > 180:
                raise RuntimeError('Startup is taking too long. Inspect desktop.log in the data folder.')
            root.after(700, poll)
        except Exception as error:
            logging.exception('Desktop startup error')
            status.set(str(error))

    def close():
        status.set('Stopping AgroVision AI...')
        root.update_idletasks()
        server.stop()
        root.destroy()

    root.protocol('WM_DELETE_WINDOW', close)
    try:
        server.start()
        root.after(500, poll)
        root.mainloop()
    finally:
        server.stop()


def main():
    multiprocessing.freeze_support()
    parser = argparse.ArgumentParser()
    parser.add_argument('--self-test', action='store_true')
    parser.add_argument('--data-dir', type=Path)
    parser.add_argument('--gui-smoke-seconds', type=int, default=0)
    args = parser.parse_args()
    data_dir = args.data_dir or Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'AgroVisionAI'
    configure(data_dir)
    mutex = None
    if os.name == 'nt' and not args.self_test:
        kernel = ctypes.windll.kernel32
        kernel.CreateMutexW.restype = ctypes.c_void_p
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        mutex = kernel.CreateMutexW(None, False, 'Local\\AgroVisionAI-Desktop-18765')
        if kernel.GetLastError() == 183:
            webbrowser.open(f'http://127.0.0.1:{PORT}')
            kernel.CloseHandle(mutex)
            return 0
    try:
        if args.self_test:
            return self_test(data_dir)
        run_gui(data_dir, args.gui_smoke_seconds)
        return 0
    except BaseException:
        logging.exception('Desktop application failed')
        if not args.self_test:
            ctypes.windll.user32.MessageBoxW(None, 'AgroVision AI could not start. See desktop.log in:\n' + str(data_dir), 'AgroVision AI', 0x10)
        return 1
    finally:
        if mutex:
            ctypes.windll.kernel32.CloseHandle(mutex)


if __name__ == '__main__':
    raise SystemExit(main())
