import type { Post } from '../api/types';

export const FEED_GAP = 20;

export type FeedPlacement = {
  posts: Post[];
  assignment: (0 | 1)[];
};

export function assignFeedColumns(posts: Post[], heights: ReadonlyMap<string, number>, previous?: FeedPlacement): FeedPlacement {
  // A refresh with the same IDs and an appended page both keep the existing columns.
  const kept = previous?.posts.every((post, index) => post.id === posts[index]?.id)
    ? previous.assignment : [];
  const totals = [0, 0];
  const assignment = posts.map((post, index) => {
    const column = kept[index] ?? (totals[0] <= totals[1] ? 0 : 1);
    const baseHeight = post.image_path ? 710 : post.purpose === 'poll' ? 375 : 185;
    const extraLines = Math.max(0, Math.ceil(post.caption.length / 35) - 1);
    totals[column] += (heights.get(post.id) ?? baseHeight + extraLines * 26) + FEED_GAP;
    return column;
  });
  return { posts, assignment };
}
