import { ApiError } from '../api/client.ts';
import type { Credentials, Registration } from '../api/types.ts';

export function validateAccountForm(data: Credentials, register = false): string | null {
  const username = data.username.trim().toLowerCase();
  const validUsername = /^[a-z0-9][a-z0-9_.]{2,29}$/u.test(username);
  const legacyEmail = username.length <= 254 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/u.test(username);
  if (!validUsername && (register || !legacyEmail)) {
    return 'Use 3–30 letters, numbers, dots or underscores; start with a letter or number.';
  }
  const passwordLength = Array.from(data.password).length;
  if (passwordLength < 10 || passwordLength > 128) {
    return 'Use a password with 10–128 characters.';
  }
  return null;
}

const fieldMessages: Record<string, string> = {
  username: 'Use a valid username.',
  password: 'Use a password with 10–128 characters.',
  display_name: 'Use a display name with 1–60 nonblank characters.',
};

export function accountErrorMessage(reason: unknown): string {
  if (!(reason instanceof ApiError)) return 'Could not sign in. Try again.';
  if (reason.code === 'network' || reason.code === 'timeout') {
    return 'Cannot connect to NTHU BITE. Start the local server and try again.';
  }
  if (reason.status === 422 && Array.isArray(reason.fields)) {
    const messages = reason.fields.flatMap(field => {
      const key = field?.field?.replace(/^body\./, '');
      return key && fieldMessages[key] ? [fieldMessages[key]] : [];
    });
    if (messages.length) return [...new Set(messages)].join(' ');
  }
  return reason.message;
}

export function normalizedAccount(data: Registration): Registration {
  return { username: data.username.trim().toLowerCase(), password: data.password };
}
