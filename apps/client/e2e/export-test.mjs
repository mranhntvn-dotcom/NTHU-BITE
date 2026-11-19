import { spawnSync } from 'node:child_process';
const env = { ...process.env, EXPO_PUBLIC_API_URL: 'http://127.0.0.1:8765/api/v1' };
const result = spawnSync('node', ['node_modules/expo/bin/cli', 'export', '--platform', 'web',
  '--clear', '--output-dir', 'artifacts/web'], { env, stdio: 'inherit' });
if (result.error) throw result.error;
process.exit(result.status ?? 1);
