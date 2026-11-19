import { useMemo, useState } from 'react';
import { Heart, MessageCircle, MoreHorizontal, Trash2, Upload } from 'lucide-react';
import { DISHES, DISH_MAP, cleanLabel } from '../data/catalog';
import { useBite } from '../state/BiteContext';
import type { Audience, Dish, Post, PostPurpose, Verdict } from '../types';
import { BiteAvatar, BiteSheet } from '../components/BiteUI';
import { DishSheet } from '../components/DishSheet';

const VERDICT_LABEL: Record<Verdict, { text: string; tone: string }> = {
  worth_it: { text: 'WORTH IT', tone: 'var(--forest)' },
  okay: { text: 'OKAY', tone: 'var(--ink-soft)' },
  skip: { text: 'SKIP', tone: 'var(--tomato)' },
};

function timeAgo(sec: number): string {
  const diff = Math.max(0, Math.floor(Date.now() / 1000) - sec);
  if (diff < 60) return 'just now';
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return `${Math.floor(diff / 86400)}d ago`;
}

export function FeedPage() {
  const {
    state,
    feedLink,
    clearFeedLink,
    createPost,
    toggleLikePost,
    votePoll,
    addComment,
    deletePost,
    setPostVisibility,
    setActiveTab,
    showToast,
  } = useBite();

  const [tab, setTab] = useState<'for_you' | 'friends'>('for_you');
  const [composerOpen, setComposerOpen] = useState(false);
  const [purpose, setPurpose] = useState<PostPurpose>('blog');
  const [caption, setCaption] = useState('');
  const [visibility, setVisibility] = useState<Audience>('public');
  const [verdict, setVerdict] = useState<Verdict | null>('worth_it');
  const [dishQuery, setDishQuery] = useState('');
  const [selectedDish, setSelectedDish] = useState<Dish | null>(null);
  const [pollOpts, setPollOpts] = useState(['', '']);
  const [photoPreview, setPhotoPreview] = useState<string | null>(null);

  const [commentDrafts, setCommentDrafts] = useState<Record<string, string>>({});
  const [managingPost, setManagingPost] = useState<Post | null>(null);
  const [inspectDish, setInspectDish] = useState<Dish | null>(null);

  if (feedLink) {
    const d = DISH_MAP.get(feedLink.dishId) ?? null;
    clearFeedLink();
    if (d) {
      setSelectedDish(d);
      setPurpose('blog');
      setComposerOpen(true);
    }
  }

  const visiblePosts = useMemo(() => {
    return state.posts.filter((p) => {
      if (tab === 'friends') return p.owner_id === state.user.id || p.visibility === 'friends';
      return p.visibility !== 'private' || p.owner_id === state.user.id;
    });
  }, [state.posts, tab, state.user.id]);

  const dishMatches = useMemo(() => {
    const q = dishQuery.trim().toLowerCase();
    if (!q) return DISHES.slice(0, 8);
    return DISHES.filter((d) => `${d.name} ${d.canteen.name}`.toLowerCase().includes(q)).slice(0, 8);
  }, [dishQuery]);

  const openTables = state.parties.filter((p) => p.status === 'open').slice(0, 3);

  function handleFileChange(file: File | undefined) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => setPhotoPreview(String(reader.result));
    reader.readAsDataURL(file);
  }

  function submitPost() {
    if (!caption.trim()) return;
    if (purpose === 'poll' && pollOpts.filter((o) => o.trim()).length < 2) {
      showToast('Add at least two poll options.');
      return;
    }
    createPost({
      purpose,
      caption,
      visibility,
      dish: selectedDish,
      verdict: purpose === 'blog' ? verdict : null,
      pollOptions: pollOpts,
      imageDataUrl: photoPreview,
    });
    setCaption('');
    setSelectedDish(null);
    setPollOpts(['', '']);
    setPhotoPreview(null);
    setComposerOpen(false);
    showToast('Posted to the campus board.');
  }

  return (
    <div className="bite-screen" style={{ maxWidth: 1080 }}>
      <header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
        <div>
          <h1 className="font-display" style={{ margin: 0, fontSize: 32, fontWeight: 800 }}>
            Feed
          </h1>
          <div style={{ fontSize: 15, color: 'var(--ink-soft)' }}>What campus is eating today.</div>
        </div>
      </header>

      {/* Hero action card */}
      <div className="bite-slab" style={{ padding: 18, display: 'flex', flexDirection: 'column', gap: 12 }}>
        <div className="font-mono" style={{ fontSize: 12, fontWeight: 700, letterSpacing: 2, color: 'var(--ink-soft)' }}>
          PRINT A RECEIPT
        </div>
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
          <button
            type="button"
            className="bite-btn primary"
            onClick={() => {
              setPurpose('blog');
              setComposerOpen(true);
            }}
          >
            Snap your tray
          </button>
          <button
            type="button"
            className="bite-btn"
            onClick={() => {
              setPurpose('question');
              setComposerOpen(true);
            }}
          >
            Ask the campus
          </button>
          <button
            type="button"
            className="bite-btn amber"
            onClick={() => {
              setPurpose('poll');
              setComposerOpen(true);
            }}
          >
            Start a lunch poll
          </button>
        </div>
      </div>

      {/* Right Now Strip */}
      {openTables.length > 0 && (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          <div className="font-mono" style={{ fontSize: 11, fontWeight: 700, letterSpacing: 1.5, color: 'var(--ink-soft)' }}>
            RIGHT NOW AT CAMPUS TABLES
          </div>
          <div className="bite-hscroll">
            {openTables.map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => setActiveTab('table')}
                className="bite-slab-sm"
                style={{
                  padding: '10px 14px',
                  minWidth: 210,
                  textAlign: 'left',
                  cursor: 'pointer',
                  background: 'var(--cream)',
                }}
              >
                <div style={{ fontWeight: 700, fontSize: 13 }}>{p.title}</div>
                <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)', marginTop: 2 }}>
                  {p.canteen_name} · {p.members.length}/{p.capacity} seated
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Feed Tabs */}
      <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
        <button
          type="button"
          className={`bite-chip ${tab === 'for_you' ? 'selected' : ''}`}
          onClick={() => setTab('for_you')}
        >
          For you
        </button>
        <button
          type="button"
          className={`bite-chip ${tab === 'friends' ? 'selected' : ''}`}
          onClick={() => setTab('friends')}
        >
          Friends
        </button>
      </div>

      {/* Posts Masonry/Grid */}
      {visiblePosts.length === 0 ? (
        <div className="bite-slab" style={{ padding: 24 }}>
          <div style={{ fontWeight: 700, fontSize: 17 }}>Nothing on this board yet</div>
          <div style={{ fontSize: 13, color: 'var(--ink-soft)', marginTop: 4 }}>
            Be the first to print a campus food receipt.
          </div>
        </div>
      ) : (
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))',
            gap: 18,
            alignItems: 'start',
          }}
        >
          {visiblePosts.map((post) => {
            const totalPollVotes = post.poll?.options.reduce((s, o) => s + o.votes, 0) ?? 0;
            const verdictMeta = post.verdict ? VERDICT_LABEL[post.verdict] : null;
            return (
              <article
                key={post.id}
                className="bite-slab"
                style={{ borderRadius: 10, padding: 16, display: 'flex', flexDirection: 'column', gap: 12 }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10, minWidth: 0 }}>
                    <BiteAvatar name={post.author_name} size={38} />
                    <div style={{ minWidth: 0 }}>
                      <div style={{ fontWeight: 700, fontSize: 14 }}>{post.author_name}</div>
                      <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                        @{post.author_username} · {timeAgo(post.created_at)}
                        {post.canteen_name ? ` · ${cleanLabel(post.canteen_name)}` : ''}
                      </div>
                    </div>
                  </div>
                  {post.owner_id === state.user.id && (
                    <button
                      type="button"
                      className="bite-icon-btn"
                      style={{ width: 38, height: 38 }}
                      aria-label="Post options"
                      onClick={() => setManagingPost(post)}
                    >
                      <MoreHorizontal size={16} />
                    </button>
                  )}
                </div>

                {post.image_data_url && (
                  <img
                    src={post.image_data_url}
                    alt={post.caption}
                    style={{
                      width: '100%',
                      maxHeight: 260,
                      objectFit: 'cover',
                      borderRadius: 10,
                      border: '2px solid var(--ink)',
                    }}
                  />
                )}

                {post.dish_name && post.dish_id && (
                  <button
                    type="button"
                    onClick={() => setInspectDish(DISH_MAP.get(post.dish_id!) ?? null)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: 8,
                      padding: '8px 12px',
                      borderRadius: 10,
                      border: '2px dashed var(--ink)',
                      background: 'var(--cream)',
                      cursor: 'pointer',
                      textAlign: 'left',
                    }}
                  >
                    <div style={{ minWidth: 0 }}>
                      <div style={{ fontWeight: 700, fontSize: 13 }}>{cleanLabel(post.dish_name)}</div>
                      {post.dish_price_twd != null && (
                        <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                          NT$ {post.dish_price_twd}
                        </div>
                      )}
                    </div>
                    {verdictMeta && (
                      <span
                        className="font-mono"
                        style={{
                          fontSize: 11,
                          fontWeight: 700,
                          color: verdictMeta.tone,
                          border: `2px solid ${verdictMeta.tone}`,
                          borderRadius: 6,
                          padding: '2px 6px',
                          flexShrink: 0,
                        }}
                      >
                        {verdictMeta.text}
                      </span>
                    )}
                  </button>
                )}

                <p style={{ margin: 0, fontSize: 15, lineHeight: 1.45 }}>{post.caption}</p>

                {post.poll && (
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                    {post.poll.options.map((opt) => {
                      const pct = totalPollVotes > 0 ? Math.round((opt.votes / totalPollVotes) * 100) : 0;
                      const picked = post.poll?.selected_id === opt.id;
                      return (
                        <button
                          key={opt.id}
                          type="button"
                          onClick={() => votePoll(post.id, opt.id)}
                          style={{
                            position: 'relative',
                            overflow: 'hidden',
                            padding: '10px 12px',
                            borderRadius: 10,
                            border: '2px solid var(--ink)',
                            background: 'var(--paper)',
                            textAlign: 'left',
                            cursor: 'pointer',
                          }}
                        >
                          <div
                            style={{
                              position: 'absolute',
                              left: 0,
                              top: 0,
                              bottom: 0,
                              width: `${pct}%`,
                              background: picked ? 'var(--mint)' : 'var(--cream)',
                              opacity: 0.85,
                            }}
                          />
                          <div
                            style={{
                              position: 'relative',
                              display: 'flex',
                              justifyContent: 'space-between',
                              fontWeight: picked ? 700 : 500,
                              fontSize: 13,
                            }}
                          >
                            <span>{opt.label}</span>
                            <span className="font-mono">
                              {opt.votes} ({pct}%)
                            </span>
                          </div>
                        </button>
                      );
                    })}
                  </div>
                )}

                <div style={{ display: 'flex', alignItems: 'center', gap: 12, paddingTop: 4 }}>
                  <button
                    type="button"
                    className={`bite-chip compact ${post.liked_by_me ? 'selected' : ''}`}
                    onClick={() => toggleLikePost(post.id)}
                  >
                    <Heart size={14} fill={post.liked_by_me ? 'currentColor' : 'none'} />
                    {post.likes_count}
                  </button>
                  <span className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)', display: 'inline-flex', alignItems: 'center', gap: 4 }}>
                    <MessageCircle size={14} /> {post.comments.length}
                  </span>
                </div>

                {post.comments.length > 0 && (
                  <div style={{ borderTop: '1px solid var(--border-subtle)', paddingTop: 8, display: 'flex', flexDirection: 'column', gap: 6 }}>
                    {post.comments.map((c) => (
                      <div key={c.id} style={{ fontSize: 13 }}>
                        <strong>{c.author_name}:</strong> {c.text}
                      </div>
                    ))}
                  </div>
                )}

                <form
                  onSubmit={(e) => {
                    e.preventDefault();
                    const txt = commentDrafts[post.id] ?? '';
                    if (!txt.trim()) return;
                    addComment(post.id, txt);
                    setCommentDrafts((d) => ({ ...d, [post.id]: '' }));
                  }}
                  style={{ display: 'flex', gap: 6 }}
                >
                  <input
                    className="bite-input"
                    style={{ minHeight: 38, padding: '6px 12px', fontSize: 13 }}
                    value={commentDrafts[post.id] ?? ''}
                    onChange={(e) => setCommentDrafts((d) => ({ ...d, [post.id]: e.target.value }))}
                    placeholder="Add a comment…"
                  />
                  <button type="submit" className="bite-btn" style={{ minHeight: 38, padding: '6px 12px', fontSize: 12 }}>
                    Send
                  </button>
                </form>
              </article>
            );
          })}
        </div>
      )}

      {/* Composer Modal */}
      <BiteSheet
        title="Create a post"
        visible={composerOpen}
        onClose={() => setComposerOpen(false)}
        footer={
          <button
            type="button"
            className="bite-btn primary"
            disabled={!caption.trim()}
            onClick={submitPost}
          >
            Publish to board
          </button>
        }
      >
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
          {(['blog', 'question', 'poll'] as PostPurpose[]).map((p) => (
            <button
              key={p}
              type="button"
              className={`bite-chip ${purpose === p ? 'selected' : ''}`}
              onClick={() => setPurpose(p)}
            >
              {p === 'blog' ? 'Tray review' : p === 'question' ? 'Question' : 'Poll'}
            </button>
          ))}
        </div>

        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>
            Caption
          </label>
          <textarea
            className="bite-input"
            rows={3}
            value={caption}
            onChange={(e) => setCaption(e.target.value)}
            placeholder={
              purpose === 'poll'
                ? 'Where should we eat tonight?'
                : purpose === 'question'
                  ? 'Is Four Seas still open past 7:30pm?'
                  : 'How was your meal today?'
            }
          />
        </div>

        {purpose === 'blog' && (
          <>
            <div>
              <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>
                Photo (optional)
              </label>
              <label className="bite-btn" style={{ width: 'fit-content' }}>
                <Upload size={16} /> Upload tray photo
                <input
                  type="file"
                  accept="image/*"
                  style={{ display: 'none' }}
                  onChange={(e) => handleFileChange(e.target.files?.[0])}
                />
              </label>
              {photoPreview && (
                <img
                  src={photoPreview}
                  alt="Preview"
                  style={{ marginTop: 8, width: '100%', maxHeight: 180, objectFit: 'cover', borderRadius: 10, border: '2px solid var(--ink)' }}
                />
              )}
            </div>

            <div>
              <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Verdict stamp</div>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                {(['worth_it', 'okay', 'skip'] as Verdict[]).map((v) => (
                  <button
                    key={v}
                    type="button"
                    className={`bite-chip ${verdict === v ? 'selected' : ''}`}
                    onClick={() => setVerdict(v)}
                  >
                    {VERDICT_LABEL[v].text}
                  </button>
                ))}
              </div>
            </div>
          </>
        )}

        {purpose === 'poll' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            <div style={{ fontWeight: 700, fontSize: 13 }}>Poll options</div>
            {pollOpts.map((opt, idx) => (
              <input
                key={idx}
                className="bite-input"
                value={opt}
                placeholder={`Option ${idx + 1}`}
                onChange={(e) =>
                  setPollOpts((cur) => cur.map((x, i) => (i === idx ? e.target.value : x)))
                }
              />
            ))}
            {pollOpts.length < 4 && (
              <button
                type="button"
                className="bite-btn"
                onClick={() => setPollOpts((cur) => [...cur, ''])}
              >
                + Add option
              </button>
            )}
          </div>
        )}

        <div>
          <label style={{ display: 'block', fontWeight: 700, fontSize: 13, marginBottom: 6 }}>
            Tag a campus dish (optional)
          </label>
          {selectedDish ? (
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8, padding: 10, border: '2px solid var(--ink)', borderRadius: 12, background: 'var(--cream)' }}>
              <span style={{ fontWeight: 700, fontSize: 13 }}>{cleanLabel(selectedDish.name)}</span>
              <button type="button" className="bite-btn" style={{ minHeight: 32, padding: '4px 10px', fontSize: 12 }} onClick={() => setSelectedDish(null)}>
                Remove
              </button>
            </div>
          ) : (
            <>
              <input
                className="bite-input"
                value={dishQuery}
                onChange={(e) => setDishQuery(e.target.value)}
                placeholder="Search dish name…"
              />
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginTop: 8 }}>
                {dishMatches.map((d) => (
                  <button
                    key={d.id}
                    type="button"
                    className="bite-chip compact"
                    onClick={() => setSelectedDish(d)}
                  >
                    {cleanLabel(d.name)}
                  </button>
                ))}
              </div>
            </>
          )}
        </div>

        <div>
          <div style={{ fontWeight: 700, fontSize: 13, marginBottom: 6 }}>Audience</div>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            {([['public', 'Community'], ['friends', 'Friends'], ['private', 'Only me']] as [Audience, string][]).map(
              ([val, label]) => (
                <button
                  key={val}
                  type="button"
                  className={`bite-chip ${visibility === val ? 'selected' : ''}`}
                  onClick={() => setVisibility(val)}
                >
                  {label}
                </button>
              )
            )}
          </div>
        </div>
      </BiteSheet>

      {/* Manage own post */}
      <BiteSheet
        title="Post options"
        visible={managingPost !== null}
        onClose={() => setManagingPost(null)}
      >
        {managingPost && (
          <>
            <div style={{ fontWeight: 700 }}>Audience</div>
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
              {([['public', 'Community'], ['friends', 'Friends'], ['private', 'Only me']] as [Audience, string][]).map(
                ([val, label]) => (
                  <button
                    key={val}
                    type="button"
                    className={`bite-btn ${managingPost.visibility === val ? 'selected' : ''}`}
                    onClick={() => {
                      setPostVisibility(managingPost.id, val);
                      setManagingPost(null);
                      showToast('Audience updated.');
                    }}
                  >
                    {label}
                  </button>
                )
              )}
            </div>
            <button
              type="button"
              className="bite-btn destructive"
              onClick={() => {
                deletePost(managingPost.id);
                setManagingPost(null);
                showToast('Post deleted.');
              }}
            >
              <Trash2 size={16} /> Delete post
            </button>
          </>
        )}
      </BiteSheet>

      {inspectDish && <DishSheet dish={inspectDish} visible onClose={() => setInspectDish(null)} />}
    </div>
  );
}
