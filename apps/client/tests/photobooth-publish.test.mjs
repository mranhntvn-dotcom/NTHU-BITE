import test from 'node:test';
import assert from 'node:assert/strict';
import { ApiError } from '../src/api/client.ts';
import { createPhotoBoothPublisher } from '../src/photoBoothPublish.ts';

const draft = () => ({ purpose: 'blog', caption: 'Campus lunch', visibility: 'public',
  image_base64: 'photo-data', capture_ticket: 'ticket-one' });

test('commit followed by lost response retries original frame, caption and audience', async () => {
  const sent = [];
  let saved = null;
  const publisher = createPhotoBoothPublisher(async payload => {
    sent.push({ ...payload });
    if (saved === null) {
      saved = { id: 'published-post', ...payload };
      throw new ApiError('Response lost', 0, 'network');
    }
    return saved;
  });
  const original = draft();
  await assert.rejects(publisher.publish(original), /Response lost/);
  original.caption = 'Changed after submit';
  original.visibility = 'private';
  const result = await publisher.publish({ ...original, capture_ticket: 'new-ticket', image_base64: 'new-photo' });
  assert.deepEqual(sent, [draft(), draft()]);
  assert.equal(result.visibility, 'public');
  assert.equal(publisher.pendingAttempt(), null);
});

test('later rejection cannot erase an already uncertain publish attempt', async () => {
  let failure = new ApiError('Temporary failure', 503, 'http');
  const sent = [];
  const publisher = createPhotoBoothPublisher(async payload => { sent.push({ ...payload }); throw failure; });
  await assert.rejects(publisher.publish(draft()));
  assert.deepEqual(publisher.pendingAttempt(), draft());
  failure = new ApiError('Camera session expired', 409, 'http');
  await assert.rejects(publisher.publish({ ...draft(), capture_ticket: 'ignored-ticket' }));
  assert.equal(sent[1].capture_ticket, 'ticket-one');
  assert.deepEqual(publisher.pendingAttempt(), draft());
  failure = new ApiError('Response lost', 0, 'network');
  await assert.rejects(publisher.publish({ ...draft(), capture_ticket: 'fresh-ticket' }));
  assert.equal(sent[2].capture_ticket, 'ticket-one');
});


test('a first definitive rejection releases the attempt so an expired capture can be retaken', async () => {
  const sent = [];
  const publisher = createPhotoBoothPublisher(async payload => {
    sent.push({ ...payload });
    if (sent.length === 1) throw new ApiError('Camera session expired', 409, 'http');
    return { id: 'fresh-post', ...payload };
  });
  await assert.rejects(publisher.publish(draft()));
  assert.equal(publisher.pendingAttempt(), null);
  const result = await publisher.publish({ ...draft(), capture_ticket: 'fresh-ticket' });
  assert.equal(result.capture_ticket, 'fresh-ticket');
});
