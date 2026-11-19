// Real FastAPI TestClient over stdio; compiled Expo assets served via route.fulfill.
// No API responses are mocked. This transport deliberately does not test TCP/CORS.
import { spawn } from 'node:child_process';
import { createInterface } from 'node:readline';
import { readFile, stat } from 'node:fs/promises';
import { resolve, extname, sep } from 'node:path';

export async function attachInProcess(context) {
  const root = resolve('../..');
  const bundle = resolve('artifacts/web');
  const child = spawn(process.env.BITE_TEST_PYTHON ?? resolve(root, 'backend/.venv/Scripts/python.exe'),
    ['-B', resolve(root, 'scripts/v2_browser_bridge.py')], { cwd: root,
      env: { ...process.env, PYTHONIOENCODING: 'utf-8' }, stdio: ['pipe', 'pipe', 'pipe'] });
  child.stderr.on('data', data => process.stderr.write(data));
  const pending = new Map();
  let closing = false;
  let sequence = 0, readyResolve, readyReject;
  const ready = new Promise((resolve, reject) => { readyResolve = resolve; readyReject = reject; });
  const lines = createInterface({ input: child.stdout });
  lines.on('line', line => {
    const response = JSON.parse(line);
    if (response.ready) readyResolve(response);
    else { pending.get(response.id)?.resolve(response); pending.delete(response.id); }
  });
  child.on('exit', code => {
    const error = new Error('FastAPI bridge exited: ' + code);
    readyReject(error);
    for (const request of pending.values()) request.reject(error);
    pending.clear();
  });
  const fixture = await ready;
  process.env.BITE_WEB_PHOTO = fixture.photo;
  const mime = { '.html': 'text/html', '.js': 'application/javascript', '.css': 'text/css',
    '.json': 'application/json', '.ttf': 'font/ttf', '.woff': 'font/woff', '.woff2': 'font/woff2',
    '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.ico': 'image/x-icon' };
  await context.route('http://127.0.0.1:8766/**', async route => {
    const url = new URL(route.request().url());
    let path = resolve(bundle, '.' + decodeURIComponent(url.pathname));
    if (path !== bundle && !path.startsWith(bundle + sep)) return route.fulfill({ status: 404 });
    if (!(await stat(path).catch(() => null))?.isFile()) path = resolve(bundle, 'index.html');
    await route.fulfill({ status: 200, contentType: mime[extname(path)] ?? 'application/octet-stream',
      body: await readFile(path) });
  });
  await context.route('http://127.0.0.1:8765/**', async route => {
    if (closing) return route.abort().catch(() => {});
    const request = route.request();
    const requestHeaders = await request.allHeaders().catch(error => {
      if (!closing) throw error;
      return {};
    });
    if (closing) return route.abort().catch(() => {});
    const id = ++sequence;
    const result = new Promise((resolve, reject) => pending.set(id, { resolve, reject }));
    child.stdin.write(JSON.stringify({ id, method: request.method(),
      path: new URL(request.url()).pathname + new URL(request.url()).search,
      headers: requestHeaders, body: request.postDataBuffer()?.toString('base64') ?? '' }) + '\n');
    try {
      const response = await result;
      if (closing) return route.abort().catch(() => {});
      const headers = response.headers;
      delete headers['content-length']; delete headers['content-encoding'];
      await route.fulfill({ status: response.status, headers, body: Buffer.from(response.body, 'base64') });
    } catch (error) {
      // Focused polling may still have a request when the fixture is deliberately
      // stopped. Unexpected bridge exits during a test must continue to fail.
      if (!closing) throw error;
    }
  });
  return async () => {
    closing = true;
    child.stdin.end();
    if (child.exitCode === null) await new Promise(resolve => child.once('exit', resolve));
    lines.close();
  };
}
