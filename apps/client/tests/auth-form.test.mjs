import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ApiError } from '../src/api/client.ts';
import { validateAccountForm, accountErrorMessage, normalizedAccount } from '../src/auth/form.ts';

const credentials = { email: 'test.account@example.com', password: 'synthetic-password' };

test('account forms accept valid credentials and registration boundaries', () => {
  assert.equal(validateAccountForm(credentials), null);
  assert.equal(validateAccountForm(credentials, ' Test '), null);
  assert.equal(validateAccountForm({ ...credentials, password: 'a'.repeat(10) }, 'n'.repeat(60)), null);
  assert.equal(validateAccountForm({ ...credentials, password: 'a'.repeat(128) }), null);
  assert.equal(validateAccountForm({ ...credentials, password: '🙂'.repeat(10) }), null);
});

test('account forms explain invalid fields instead of silently disabling submit', () => {
  for (const email of ['', 'name', 'name@', '@example.com', 'name@example', 'name @example.com']) {
    assert.match(validateAccountForm({ ...credentials, email }), /email/);
  }
  for (const password of ['', 'a'.repeat(9), 'a'.repeat(129)]) {
    assert.match(validateAccountForm({ ...credentials, password }), /10–128/);
  }
  for (const name of ['', '   ', 'n'.repeat(61)]) {
    assert.match(validateAccountForm(credentials, name), /display name/);
  }
});

test('normalization preserves password characters', () => {
  assert.deepEqual(normalizedAccount({
    email: '  TEST.Account@example.com ', password: '  synthetic-password  ', display_name: ' Test ',
  }), { email: 'test.account@example.com', password: '  synthetic-password  ', display_name: 'Test' });
});

test('safe field messages explain server rejection without reflecting submitted values', () => {
  const message = accountErrorMessage(new ApiError('Invalid input', 422, 'validation', [
    { field: 'body.email', message: 'private raw email' },
    { field: 'body.password', message: 'private raw password' },
    { field: 'body.email', message: 'duplicate' },
  ]));
  assert.equal(message, 'Enter a valid email address. Use a password with 10–128 characters.');
  assert.equal(message.includes('private'), false);
});

test('connection and HTTP errors give actionable distinct feedback', () => {
  assert.match(accountErrorMessage(new ApiError('raw', 0, 'network')), /Start the local server/);
  assert.match(accountErrorMessage(new ApiError('raw', 0, 'timeout')), /Start the local server/);
  assert.equal(accountErrorMessage(new ApiError('Account already exists', 409, '409')), 'Account already exists');
  assert.equal(accountErrorMessage(new ApiError('Try again in a minute', 429, '429')), 'Try again in a minute');
  assert.equal(accountErrorMessage(new Error('private detail')), 'Could not sign in. Try again.');
});
