import test from 'node:test';
import assert from 'node:assert/strict';
import { assignFeedColumns } from '../src/feed/masonry.ts';

const photo = { id: 'photo', purpose: 'blog', image_path: '/photo', caption: 'Lunch' };
const poll = { id: 'poll', purpose: 'poll', image_path: null, caption: 'Where to eat?' };
const question = { id: 'question', purpose: 'question', image_path: null, caption: 'Any suggestions?' };
const older = { ...question, id: 'older' };
const posts = [photo, question, poll];

test('estimated heights put several short posts beside a photo', () => {
  assert.deepEqual(assignFeedColumns([...posts, older], new Map()).assignment, [0, 1, 1, 1]);
});

test('fresh data for the same IDs keeps the existing assignments', () => {
  const previous = assignFeedColumns(posts, new Map());
  const updated = posts.map(post => ({ ...post, likes_count: 1 }));
  const heights = new Map([['photo', 300], ['question', 400]]);

  assert.deepEqual(assignFeedColumns(updated, heights, previous).assignment, [0, 1, 1]);
});

test('an appended post goes into the shorter measured column including card gaps', () => {
  const previous = assignFeedColumns(posts, new Map());
  const heights = new Map([['photo', 410], ['question', 150], ['poll', 250]]);

  assert.deepEqual(assignFeedColumns([...posts, older], heights, previous).assignment, [0, 1, 1, 0]);
});

test('a new leading post starts a new assignment in feed order', () => {
  const previous = assignFeedColumns(posts, new Map());
  const newest = { ...question, id: 'newest' };

  assert.deepEqual(assignFeedColumns([newest, ...posts], new Map(), previous).assignment, [0, 1, 0, 0]);
});
