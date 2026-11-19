import type { ComponentType } from 'react';
import { CalendarDays, Compass, MessageCircle, Moon, Sun, User, Users, Utensils } from 'lucide-react';
import { BiteWordmark } from './components/BiteUI';
import { ChatPage } from './pages/ChatPage';
import { DiscoverPage } from './pages/DiscoverPage';
import { FeedPage } from './pages/FeedPage';
import { PlannerPage } from './pages/PlannerPage';
import { ProfilePage } from './pages/ProfilePage';
import { TablePage } from './pages/TablePage';
import { BiteProvider, useBite } from './state/BiteContext';
import type { TabId } from './types';

const NAV_ITEMS: { id: TabId; label: string; icon: ComponentType<{ size?: number }> }[] = [
  { id: 'discover', label: 'Discover', icon: Compass },
  { id: 'planner', label: 'Planner', icon: CalendarDays },
  { id: 'feed', label: 'Feed', icon: Utensils },
  { id: 'table', label: 'Table', icon: Users },
  { id: 'chat', label: 'Chat', icon: MessageCircle },
  { id: 'profile', label: 'Profile', icon: User },
];

function AppShell() {
  const { state, activeTab, setActiveTab, toggleTheme, toastMessage } = useBite();
  const unreadChats = state.conversations.reduce((sum, c) => sum + c.unread, 0);

  return (
    <div className="bite-shell">
      {/* Desktop Left Navigation Rail */}
      <aside className="bite-sidebar" aria-label="Primary navigation">
        <div style={{ marginBottom: 14 }}>
          <BiteWordmark />
        </div>

        <nav style={{ display: 'flex', flexDirection: 'column', gap: 6, flex: 1 }}>
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
            const active = activeTab === id;
            const badge = id === 'chat' ? unreadChats : 0;
            return (
              <button
                key={id}
                type="button"
                onClick={() => setActiveTab(id)}
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: 10,
                  padding: '10px 12px',
                  borderRadius: 12,
                  border: active ? '2px solid var(--ink)' : '2px solid transparent',
                  background: active ? 'var(--amber)' : 'transparent',
                  color: active ? 'var(--on-accent)' : 'var(--ink-soft)',
                  fontWeight: active ? 800 : 600,
                  fontSize: 15,
                  cursor: 'pointer',
                  textAlign: 'left',
                  position: 'relative',
                }}
              >
                <Icon size={20} />
                <span style={{ flex: 1 }}>{label}</span>
                {badge > 0 && (
                  <span
                    className="font-mono"
                    style={{
                      minWidth: 20,
                      height: 20,
                      borderRadius: 999,
                      background: 'var(--notification)',
                      color: '#fff',
                      fontSize: 11,
                      fontWeight: 700,
                      display: 'inline-flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      border: '1.5px solid var(--ink)',
                      padding: '0 5px',
                    }}
                  >
                    {badge}
                  </span>
                )}
              </button>
            );
          })}
        </nav>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 8, paddingTop: 12, borderTop: '2px dashed var(--border-subtle)' }}>
          <button
            type="button"
            className="bite-btn"
            style={{ justifyContent: 'flex-start', minHeight: 40, padding: '6px 12px', fontSize: 13 }}
            onClick={toggleTheme}
          >
            {state.theme === 'day' ? <Moon size={16} /> : <Sun size={16} />}
            {state.theme === 'day' ? 'Night Market' : 'Day Receipt'}
          </button>
          <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)', paddingLeft: 4 }}>
            NTHU campus · Hsinchu
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="bite-main">
        {activeTab === 'discover' && <DiscoverPage />}
        {activeTab === 'planner' && <PlannerPage />}
        {activeTab === 'feed' && <FeedPage />}
        {activeTab === 'table' && <TablePage />}
        {activeTab === 'chat' && <ChatPage />}
        {activeTab === 'profile' && <ProfilePage />}
      </main>

      {/* Mobile Bottom Dock */}
      <nav className="bite-bottom-bar" aria-label="Mobile navigation">
        <div className="bite-bottom-dock">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
            const active = activeTab === id;
            const badge = id === 'chat' ? unreadChats : 0;
            return (
              <button
                key={id}
                type="button"
                onClick={() => setActiveTab(id)}
                style={{
                  flex: 1,
                  minHeight: 50,
                  borderRadius: 14,
                  border: active ? '2px solid var(--ink)' : '2px solid transparent',
                  background: active ? 'var(--amber)' : 'transparent',
                  color: active ? 'var(--on-accent)' : 'var(--ink-soft)',
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                  gap: 2,
                  fontSize: 10,
                  fontWeight: 700,
                  cursor: 'pointer',
                  position: 'relative',
                }}
              >
                <Icon size={18} />
                <span>{label}</span>
                {badge > 0 && <span className="unread-dot">{badge}</span>}
              </button>
            );
          })}
        </div>
      </nav>

      {toastMessage && (
        <div className="bite-toast" role="status" aria-live="polite">
          {toastMessage}
        </div>
      )}
    </div>
  );
}

export default function App() {
  return (
    <BiteProvider>
      <AppShell />
    </BiteProvider>
  );
}
