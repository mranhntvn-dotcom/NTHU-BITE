import assert from 'node:assert/strict';
import { test } from 'node:test';
import { imageFitsUpload, MAX_IMAGE_BYTES } from '../src/imagePolicy.ts';

test('image upload allows exactly 5 MB and rejects excess decoded bytes including padding', () => {
  assert.equal(imageFitsUpload(Buffer.alloc(2_000_001).toString('base64')), true);
  assert.equal(imageFitsUpload(Buffer.alloc(MAX_IMAGE_BYTES).toString('base64')), true);
  assert.equal(imageFitsUpload(Buffer.alloc(MAX_IMAGE_BYTES + 1).toString('base64')), false);
  assert.equal(imageFitsUpload(Buffer.alloc(MAX_IMAGE_BYTES + 2).toString('base64')), false);
  assert.equal(imageFitsUpload(''), false);
  assert.equal(imageFitsUpload(null), false);
  assert.equal(imageFitsUpload('abc'), false);
});
