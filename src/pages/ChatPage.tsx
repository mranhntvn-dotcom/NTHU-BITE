import { useMemo, useState } from 'react';
import { ArrowLeft, Check, MessageSquarePlus, Search, Send, Utensils } from 'lucide-react';
import { DISHES, DISH_MAP, cleanLabel } from '../data/catalog';
import { useBite } from '../state/BiteContext';
import type { Conversation, Dish } from '../types';
import { Bibi, BiteAvatar, BiteSheet, DishArt } from '../components/BiteUI';
import { DishSheet } from '../components/DishSheet';

const CAMPUS_PEERS = [
  { id: 'u-mei', name: 'Mei Chen', subtitle: 'CS ’26 · Xiao Chi Bu regular' },
  { id: 'u-kai', name: 'Kai Wu', subtitle: 'EE ’25 · Fengyun Bento Club' },
  { id: 'u-yuna', name: 'Yuna Tsai', subtitle: 'Art & Tech ’27 · Shuimu dumplings' },
  { id: 'u-leo', name: 'Leo Huang', subtitle: 'Math ’26 · High-protein hunter' },
];

type FilterKind = 'all' | 'requests' | 'tables' | 'unread';

function formatClock(sec: number): string {
  return new Date(sec * 1000 + 8 * 3600000).toISOString().slice(11, 16);
}

function formatLastSeen(sec?: number): string {
  if (!sec) return '';
  const diff = Math.max(0, Math.floor(Date.now() / 1000) - sec);
  if (diff < 60) return 'now';
  if (diff < 3600) return `${Math.floor(diff / 60)}m`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h`;
  return `${Math.floor(diff / 86400)}d`;
}

export function ChatPage() {
  const {
    state,
    activeChatId,
    openChat,
    sendMessage,
    acceptMessageRequest,
    startDirectChat,
    markChatRead,
    showToast,
  } = useBite();

  const [filter, setFilter] = useState<FilterKind>('all');
  const [search, setSearch] = useState('');
  const [draft, setDraft] = useState('');
  const [mobileShowThread, setMobileShowThread] = useState(Boolean(activeChatId));
  const [newChatOpen, setNewChatOpen] = useState(false);
  const [dishPickerOpen, setDishPickerOpen] = useState(false);
  const [dishSearch, setDishSearch] = useState('');
  const [inspectDish, setInspectDish] = useState<Dish | null>(null);

  const selectedId = activeChatId ?? state.conversations[0]?.id ?? null;

  const filteredConversations = useMemo(() => {
    const q = search.trim().toLowerCase();
    return state.conversations.filter((c) => {
      if (filter === 'requests' && !c.request_pending) return false;
      if (filter === 'tables' && c.kind !== 'table') return false;
      if (filter === 'unread' && c.unread === 0) return false;
      if (q) {
        const lastMsg = c.messages[c.messages.length - 1]?.text ?? '';
        if (!`${c.name} ${lastMsg}`.toLowerCase().includes(q)) return false;
      }
      return true;
    });
  }, [state.conversations, filter, search]);

  const activeConv: Conversation | null = useMemo(
    () => state.conversations.find((c) => c.id === selectedId) ?? filteredConversations[0] ?? null,
    [state.conversations, selectedId, filteredConversations]
  );

  const requestCount = state.conversations.filter((c) => c.request_pending).length;
  const unreadTotal = state.conversations.reduce((s, c) => s + c.unread, 0);

  const dishChoices = useMemo(() => {
    const q = dishSearch.trim().toLowerCase();
    const list = q
      ? DISHES.filter((d) => `${d.name} ${d.description} ${d.canteen.name}`.toLowerCase().includes(q))
      : DISHES;
    return list.slice(0, 14);
  }, [dishSearch]);

  function selectConversation(id: string) {
    openChat(id);
    markChatRead(id);
    setMobileShowThread(true);
  }

  function handleSend() {
    if (!activeConv || !draft.trim()) return;
    sendMessage(activeConv.id, draft);
    setDraft('');
  }

  return (
    <div className="bite-screen wide">
      <header style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'flex-end', gap: 12 }}>
        <div>
          <div className="font-mono" style={{ fontSize: 12, letterSpacing: 2 }}>
            CAMPUS INBOX · TABLE & DIRECT CHATS
          </div>
          <h1 className="font-display" style={{ margin: '4px 0 0', fontSize: 32, fontWeight: 800 }}>
            Chat
          </h1>
        </div>
        <button type="button" className="bite-btn primary" onClick={() => setNewChatOpen(true)}>
          <MessageSquarePlus size={18} /> New message
        </button>
      </header>

      <div className="bite-chat-layout">
        {/* Conversation list */}
        <aside className={`bite-slab bite-chat-list ${mobileShowThread ? 'mobile-hidden' : ''}`}>
          <div style={{ padding: 14, borderBottom: '2px solid var(--border-subtle)', display: 'flex', flexDirection: 'column', gap: 10 }}>
            <div style={{ position: 'relative' }}>
              <Search
                size={16}
                style={{ position: 'absolute', left: 14, top: '50%', transform: 'translateY(-50%)', color: 'var(--ink-soft)' }}
              />
              <input
                className="bite-input"
                style={{ paddingLeft: 38, minHeight: 42, fontSize: 14 }}
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Search people or tables…"
              />
            </div>

            <div className="bite-hscroll">
              <button
                type="button"
                className={`bite-chip compact ${filter === 'all' ? 'selected' : ''}`}
                onClick={() => setFilter('all')}
              >
                All
              </button>
              <button
                type="button"
                className={`bite-chip compact ${filter === 'tables' ? 'selected' : ''}`}
                onClick={() => setFilter('tables')}
              >
                Tables
              </button>
              <button
                type="button"
                className={`bite-chip compact ${filter === 'requests' ? 'selected' : ''}`}
                onClick={() => setFilter('requests')}
              >
                Requests{requestCount > 0 ? ` (${requestCount})` : ''}
              </button>
              <button
                type="button"
                className={`bite-chip compact ${filter === 'unread' ? 'selected' : ''}`}
                onClick={() => setFilter('unread')}
              >
                Unread{unreadTotal > 0 ? ` (${unreadTotal})` : ''}
              </button>
            </div>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', overflowY: 'auto', flex: 1 }}>
            {filteredConversations.length === 0 ? (
              <div style={{ padding: 24, textAlign: 'center', color: 'var(--ink-soft)', fontSize: 13 }}>
                No conversations match this filter.
              </div>
            ) : (
              filteredConversations.map((conv) => {
                const last = conv.messages[conv.messages.length - 1];
                const isActive = activeConv?.id === conv.id;
                return (
                  <button
                    key={conv.id}
                    type="button"
                    onClick={() => selectConversation(conv.id)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 12,
                      padding: '12px 14px',
                      border: 0,
                      borderBottom: '1.5px solid var(--border-subtle)',
                      background: isActive ? 'var(--cream)' : 'transparent',
                      cursor: 'pointer',
                      textAlign: 'left',
                    }}
                  >
                    <BiteAvatar name={conv.name} size={42} ring={conv.kind === 'table'} />
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 6 }}>
                        <span style={{ fontWeight: 700, fontSize: 14, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                          {conv.name}
                        </span>
                        <span className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)', flexShrink: 0 }}>
                          {formatLastSeen(last?.created_at)}
                        </span>
                      </div>
                      <div
                        style={{
                          fontSize: 12,
                          color: 'var(--ink-soft)',
                          marginTop: 2,
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          whiteSpace: 'nowrap',
                        }}
                      >
                        {conv.request_pending
                          ? 'Message request · tap to review'
                          : last
                            ? `${last.sender_id === state.user.id ? 'You: ' : ''}${last.text}`
                            : 'No messages yet — say hi!'}
                      </div>
                    </div>
                    {conv.unread > 0 && (
                      <span
                        className="font-mono"
                        style={{
                          minWidth: 22,
                          height: 22,
                          borderRadius: 999,
                          background: 'var(--notification)',
                          color: '#fff',
                          border: '2px solid var(--ink)',
                          fontSize: 11,
                          fontWeight: 700,
                          display: 'inline-flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          padding: '0 5px',
                        }}
                      >
                        {conv.unread}
                      </span>
                    )}
                  </button>
                );
              })
            )}
          </div>
        </aside>

        {/* Active Thread */}
        <section className={`bite-slab bite-chat-thread ${!mobileShowThread ? 'mobile-hidden' : ''}`}>
          {!activeConv ? (
            <div style={{ padding: 36, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12, margin: 'auto' }}>
              <Bibi mood="curious" />
              <div className="font-display" style={{ fontSize: 20, fontWeight: 800 }}>
                Pick a chat or start a new one
              </div>
              <button type="button" className="bite-btn primary" onClick={() => setNewChatOpen(true)}>
                New message
              </button>
            </div>
          ) : (
            <>
              {/* Thread Header */}
              <div
                style={{
                  padding: '12px 16px',
                  borderBottom: '2px solid var(--ink)',
                  background: 'var(--cream)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: 10,
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: 10, minWidth: 0 }}>
                  <button
                    type="button"
                    className="bite-icon-btn bite-chat-back"
                    aria-label="Back to chats"
                    onClick={() => setMobileShowThread(false)}
                  >
                    <ArrowLeft size={18} />
                  </button>
                  <BiteAvatar name={activeConv.name} size={40} ring={activeConv.kind === 'table'} />
                  <div style={{ minWidth: 0 }}>
                    <div style={{ fontWeight: 800, fontSize: 16, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                      {activeConv.name}
                    </div>
                    <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                      {activeConv.kind === 'table' ? 'TABLE CHAT' : 'DIRECT MESSAGE'} · {activeConv.members.length} members
                    </div>
                  </div>
                </div>
                {activeConv.request_pending && (
                  <button
                    type="button"
                    className="bite-btn mint"
                    style={{ minHeight: 36, padding: '6px 12px', fontSize: 12 }}
                    onClick={() => {
                      acceptMessageRequest(activeConv.id);
                      showToast('Message request accepted.');
                    }}
                  >
                    <Check size={15} /> Accept request
                  </button>
                )}
              </div>

              {/* Messages */}
              <div style={{ flex: 1, overflowY: 'auto', padding: 16, display: 'flex', flexDirection: 'column', gap: 12 }}>
                {activeConv.request_pending && (
                  <div
                    style={{
                      padding: 12,
                      borderRadius: 12,
                      background: 'var(--cream)',
                      border: '2px dashed var(--ink)',
                      fontSize: 13,
                    }}
                  >
                    <strong>Message request:</strong> Accept to confirm you want to chat, or reply directly below.
                  </div>
                )}

                {activeConv.messages.length === 0 ? (
                  <div style={{ margin: 'auto', textAlign: 'center', color: 'var(--ink-soft)', fontSize: 14 }}>
                    No messages yet. Say hello or share a campus dish!
                  </div>
                ) : (
                  activeConv.messages.map((msg) => {
                    const isMe = msg.sender_id === state.user.id;
                    const sharedDish = msg.kind === 'dish' && msg.dish_id ? DISH_MAP.get(msg.dish_id) : null;
                    return (
                      <div
                        key={msg.id}
                        style={{
                          alignSelf: isMe ? 'flex-end' : 'flex-start',
                          maxWidth: '78%',
                          display: 'flex',
                          flexDirection: 'column',
                          alignItems: isMe ? 'flex-end' : 'flex-start',
                          gap: 3,
                        }}
                      >
                        {!isMe && (
                          <span className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)', paddingLeft: 4 }}>
                            {msg.sender_name}
                          </span>
                        )}

                        {sharedDish ? (
                          <button
                            type="button"
                            onClick={() => setInspectDish(sharedDish)}
                            className="bite-slab-sm"
                            style={{
                              padding: 10,
                              display: 'flex',
                              alignItems: 'center',
                              gap: 10,
                              background: isMe ? 'var(--amber)' : 'var(--surface)',
                              color: isMe ? 'var(--on-accent)' : 'var(--ink)',
                              cursor: 'pointer',
                              textAlign: 'left',
                            }}
                          >
                            <DishArt dish={sharedDish} size={42} />
                            <div>
                              <div style={{ fontWeight: 700, fontSize: 13 }}>{cleanLabel(sharedDish.name)}</div>
                              <div className="font-mono" style={{ fontSize: 11, opacity: 0.85 }}>
                                {cleanLabel(sharedDish.canteen.name)} · NT$ {sharedDish.price_twd}
                              </div>
                            </div>
                          </button>
                        ) : (
                          <div
                            style={{
                              padding: '10px 14px',
                              borderRadius: 16,
                              border: '2px solid var(--ink)',
                              background: isMe ? 'var(--forest)' : 'var(--surface)',
                              color: isMe ? 'var(--on-primary)' : 'var(--ink)',
                              boxShadow: '2px 2px 0 0 var(--shadow)',
                              fontSize: 14,
                              lineHeight: 1.45,
                            }}
                          >
                            {msg.text}
                          </div>
                        )}
                        <span className="font-mono" style={{ fontSize: 10, color: 'var(--ink-soft)', padding: '0 4px' }}>
                          {formatClock(msg.created_at)}
                        </span>
                      </div>
                    );
                  })
                )}
              </div>

              {/* Composer */}
              <div
                style={{
                  padding: 12,
                  borderTop: '2px solid var(--ink)',
                  background: 'var(--paper)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 8,
                }}
              >
                <button
                  type="button"
                  className="bite-icon-btn"
                  title="Share a dish"
                  aria-label="Share a dish"
                  onClick={() => {
                    setDishSearch('');
                    setDishPickerOpen(true);
                  }}
                >
                  <Utensils size={18} />
                </button>
                <input
                  className="bite-input"
                  style={{ flex: 1, minHeight: 44 }}
                  value={draft}
                  onChange={(e) => setDraft(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter' && !e.shiftKey) {
                      e.preventDefault();
                      handleSend();
                    }
                  }}
                  placeholder={`Message ${activeConv.name}…`}
                />
                <button type="button" className="bite-btn primary" disabled={!draft.trim()} onClick={handleSend}>
                  <Send size={16} /> Send
                </button>
              </div>
            </>
          )}
        </section>
      </div>

      {/* New DM Sheet */}
      <BiteSheet title="New message" visible={newChatOpen} onClose={() => setNewChatOpen(false)}>
        <div style={{ fontSize: 13, color: 'var(--ink-soft)' }}>
          Start a direct message with an NTHU classmate.
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
          {CAMPUS_PEERS.map((peer) => (
            <button
              key={peer.id}
              type="button"
              className="bite-btn"
              style={{ justifyContent: 'flex-start', padding: '10px 14px', height: 'auto' }}
              onClick={() => {
                const cid = startDirectChat(peer.name, peer.id);
                setNewChatOpen(false);
                selectConversation(cid);
              }}
            >
              <BiteAvatar name={peer.name} size={38} />
              <div style={{ textAlign: 'left' }}>
                <div style={{ fontWeight: 700, fontSize: 14 }}>{peer.name}</div>
                <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                  {peer.subtitle}
                </div>
              </div>
            </button>
          ))}
        </div>
      </BiteSheet>

      {/* Share Dish in Chat Sheet */}
      <BiteSheet title="Share a campus dish" visible={dishPickerOpen} onClose={() => setDishPickerOpen(false)}>
        <input
          className="bite-input"
          value={dishSearch}
          onChange={(e) => setDishSearch(e.target.value)}
          placeholder="Search curry, noodles, bento…"
        />
        <div style={{ display: 'flex', flexDirection: 'column', gap: 8, maxHeight: 320, overflowY: 'auto' }}>
          {dishChoices.map((d) => (
            <button
              key={d.id}
              type="button"
              onClick={() => {
                if (activeConv) {
                  sendMessage(activeConv.id, '', d);
                  setDishPickerOpen(false);
                  showToast(`Shared ${cleanLabel(d.name)} in chat.`);
                }
              }}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 10,
                padding: 10,
                borderRadius: 12,
                border: '2px solid var(--ink)',
                background: 'var(--surface)',
                cursor: 'pointer',
                textAlign: 'left',
              }}
            >
              <DishArt dish={d} size={38} />
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{ fontWeight: 700, fontSize: 13 }}>{cleanLabel(d.name)}</div>
                <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)' }}>
                  {cleanLabel(d.canteen.name)}
                </div>
              </div>
              <span className="font-mono" style={{ fontWeight: 700, fontSize: 13 }}>
                NT$ {d.price_twd}
              </span>
            </button>
          ))}
        </div>
      </BiteSheet>

      {inspectDish && <DishSheet dish={inspectDish} visible onClose={() => setInspectDish(null)} />}
    </div>
  );
}
