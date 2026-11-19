import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ApiError } from '../src/api/client.ts';
import { validateAccountForm, accountErrorMessage, normalizedAccount } from '../src/auth/form.ts';

const credentials = { username: 'test.account', password: 'synthetic-password' };

test('username forms accept registration and password boundaries', () => {
  for (const username of ['abc', 'STUDENT_01', 'student.name', 'a'.repeat(30)]) {
    assert.equal(validateAccountForm({ ...credentials, username }, true), null);
  }
  for (const password of ['a'.repeat(10), 'a'.repeat(128), '🙂'.repeat(10)]) {
    assert.equal(validateAccountForm({ ...credentials, password }, true), null);
  }
});

test('username forms reject invalid registration and preserve legacy login', () => {
  for (const username of ['', 'ab', 'a'.repeat(31), 'name surname', '_name', 'tên', 'name@example.com']) {
    assert.match(validateAccountForm({ ...credentials, username }, true), /3–30/);
  }
  assert.equal(validateAccountForm({ ...credentials, username: 'old@example.com' }), null);
  assert.match(validateAccountForm({ ...credentials, username: 'invalid@' }), /3–30/);
  for (const password of ['', 'a'.repeat(9), 'a'.repeat(129)]) {
    assert.match(validateAccountForm({ ...credentials, password }), /10–128/);
  }
});

test('normalization preserves password characters', () => {
  assert.deepEqual(normalizedAccount({
    username: '  TEST.Account ', password: '  synthetic-password  ',
  }), { username: 'test.account', password: '  synthetic-password  ' });
});

test('safe field messages explain server rejection without reflecting submitted values', () => {
  const message = accountErrorMessage(new ApiError('Invalid input', 422, 'validation', [
    { field: 'body.username', message: 'private raw username' },
    { field: 'body.password', message: 'private raw password' },
    { field: 'body.username', message: 'duplicate' },
  ]));
  assert.equal(message, 'Use a valid username. Use a password with 10–128 characters.');
  assert.equal(message.includes('private'), false);
});

test('connection and HTTP errors give actionable distinct feedback', () => {
  assert.match(accountErrorMessage(new ApiError('raw', 0, 'network')), /Start the local server/);
  assert.match(accountErrorMessage(new ApiError('raw', 0, 'timeout')), /Start the local server/);
  assert.equal(accountErrorMessage(new ApiError('Account already exists', 409, '409')), 'Account already exists');
  assert.equal(accountErrorMessage(new ApiError('Try again in a minute', 429, '429')), 'Try again in a minute');
  assert.equal(accountErrorMessage(new Error('private detail')), 'Could not sign in. Try again.');
});
