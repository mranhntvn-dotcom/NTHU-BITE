import { ApiError } from '../api/client.ts';
import type { Credentials, Registration } from '../api/types.ts';

export function validateAccountForm(data: Credentials, displayName?: string): string | null {
  const email = data.email.trim();
  if (email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/u.test(email)) {
    return 'Enter a valid email address, such as name@example.com.';
  }
  const passwordLength = Array.from(data.password).length;
  if (passwordLength < 10 || passwordLength > 128) {
    return 'Use a password with 10–128 characters.';
  }
  if (displayName !== undefined &&
      (displayName.trim().length === 0 || Array.from(displayName.trim()).length > 60)) {
    return 'Use a display name with 1–60 nonblank characters.';
  }
  return null;
}

const fieldMessages: Record<string, string> = {
  email: 'Enter a valid email address.',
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
  return { email: data.email.trim().toLowerCase(), password: data.password,
    display_name: data.display_name.trim() };
}
