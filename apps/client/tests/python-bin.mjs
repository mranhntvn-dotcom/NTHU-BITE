import { existsSync } from 'node:fs';
import path from 'node:path';

/** Python for catalog-reading tests: BITE_TEST_PYTHON, then backend/.venv or .venv (Windows or POSIX layout), then PATH. */
export function pythonBin(root) {
  if (process.env.BITE_TEST_PYTHON && existsSync(process.env.BITE_TEST_PYTHON)) return process.env.BITE_TEST_PYTHON;
  const bin = process.platform === 'win32' ? 'Scripts/python.exe' : 'bin/python';
  const found = ['backend/.venv', '.venv'].map(dir => path.join(root, dir, bin)).find(existsSync);
  return found ?? (process.platform === 'win32' ? 'python' : 'python3');
}
