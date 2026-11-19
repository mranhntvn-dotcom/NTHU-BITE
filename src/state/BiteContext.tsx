import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react';
import type { ReactNode } from 'react';
import { CANTEENS, DISH_MAP, getTaiwanNowParts } from '../data/catalog';
import type {
  Audience,
  AvatarLook,
  Conversation,
  DailyPlan,
  Dish,
  FoodPassportData,
  MealLog,
  MealParty,
  Post,
  PostPurpose,
  QuestDef,
  TabId,
  ThemeName,
  UserProfile,
  Verdict,
} from '../types';

const STORAGE_KEY = 'nthu_bite_state_v1';

type PersistedState = {
  theme: ThemeName;
  user: UserProfile;
  avatar: AvatarLook;
  passport: FoodPassportData;
  plans: Record<string, DailyPlan>;
  mealLogs: MealLog[];
  posts: Post[];
  parties: MealParty[];
  conversations: Conversation[];
  claimedQuests: string[];
  xp: number;
};

function taipeiToday(): string {
  return getTaiwanNowParts().dateStr;
}

function epochForTaipeiToday(hour: number, minute = 0): number {
  const today = taipeiToday();
  const [y, m, d] = today.split('-').map(Number);
  return Math.floor(Date.UTC(y, m - 1, d, hour - 8, minute) / 1000);
}

function makeSeedState(): PersistedState {
  const today = taipeiToday();
  const lunchAt = epochForTaipeiToday(12, 15);
  const dinnerAt = epochForTaipeiToday(18, 10);
  const tomorrowDinnerAt = dinnerAt + 86400;
  const nowSec = Math.floor(Date.now() / 1000);

  const d1 = DISH_MAP.get(2)!; // [Haofu Curry] Beef Curry
  const d2 = DISH_MAP.get(2290) ?? DISH_MAP.get(67)!; // Beef noodles
  const d3 = DISH_MAP.get(2016) ?? DISH_MAP.get(101)!; // Burger

  return {
    theme: 'day',
    user: {
      id: 'me',
      username: 'bitemate',
      display_name: 'Alex Lin',
      bio: 'CS undergrad hunting for high-protein bowls under NT$ 120 around Xiao Chi Bu & Fengyun.',
      following_count: 14,
      followers_count: 19,
    },
    avatar: {
      skin: '#F5C9A6',
      hairStyle: 'part',
      hairColor: '#2B211E',
      expression: 'bright',
      topStyle: 'varsity',
      topColor: '#1E7A55',
      bottomStyle: 'pants',
      bottomColor: '#2B3A4A',
      shoesColor: '#1B1B1B',
    },
    passport: {
      visibility: 'public',
      invite_line: 'Always down for beef noodles or curry after afternoon lab.',
      favorite_dish_ids: [d1.id, d2.id, d3.id],
      want_to_try_shop_ids: [1101, 2105, 2108],
      stories: [
        {
          prompt_id: 'comfort',
          answer: 'Rainy evening Taiwanese beef noodle soup at Xiao Chi Bu warms the whole week.',
        },
      ],
    },
    plans: {
      [today]: {
        plan_date: today,
        budget_twd: 200,
        total_twd: d1.price_twd + d3.price_twd,
        mode: 'balanced',
        meal_slots: [
          { slot: 'breakfast', dish_id: d3.id },
          { slot: 'lunch', dish_id: d1.id },
        ],
        created_at: nowSec - 3600,
      },
    },
    mealLogs: [
      {
        id: 'log-seed-1',
        dish_id: d1.id,
        dish_name: d1.name,
        canteen_name: d1.canteen.name,
        meal_date: today,
        actual_spend_twd: d1.price_twd,
        calories_kcal: d1.kcal,
        protein_g: d1.protein_g,
        carbs_g: d1.carb_g,
        fat_g: d1.fat_g,
        nutrition_source: d1.nutrition_source,
        logged_at: nowSec - 1800,
      },
    ],
    posts: [
      {
        id: 'post-seed-1',
        owner_id: 'u-mei',
        author_name: 'Mei Chen',
        author_username: 'meichen',
        purpose: 'blog',
        caption: 'Haofu Beef Curry hit the spot after algorithms class — 28g protein and super fast line today.',
        created_at: nowSec - 2400,
        visibility: 'public',
        dish_id: d1.id,
        dish_name: d1.name,
        dish_price_twd: d1.price_twd,
        canteen_name: d1.canteen.name,
        verdict: 'worth_it',
        image_data_url: '/assets/catalog/dishes/2290.jpg',
        liked_by_me: false,
        likes_count: 11,
        comments: [
          {
            id: 'c-1',
            author_id: 'u-kai',
            author_name: 'Kai Wu',
            text: 'Agreed, adding an extra soft egg makes it even better.',
            created_at: nowSec - 1500,
          },
        ],
        poll: null,
      },
      {
        id: 'post-seed-2',
        owner_id: 'u-kai',
        author_name: 'Kai Wu',
        author_username: 'kaiwu',
        purpose: 'poll',
        caption: 'Where are we grabbing dinner before the 7pm club rehearsal?',
        created_at: nowSec - 5400,
        visibility: 'public',
        dish_id: null,
        dish_name: null,
        dish_price_twd: null,
        canteen_name: 'Shuimu · 水木餐廳',
        verdict: null,
        image_data_url: null,
        liked_by_me: true,
        likes_count: 6,
        comments: [],
        poll: {
          options: [
            { id: 'opt-1', label: 'Xiao Chi Bu Beef Noodles', votes: 8 },
            { id: 'opt-2', label: 'Shuimu Four Seas Dumplings', votes: 12 },
            { id: 'opt-3', label: 'Fengyun Tong Shi Bento', votes: 5 },
          ],
          selected_id: null,
        },
      },
    ],
    parties: [
      {
        id: 'party-seed-1',
        title: 'Post-Lab Curry & Bento Table',
        canteen_id: CANTEENS[0].id,
        canteen_name: CANTEENS[0].name,
        meal: 'lunch',
        scheduled_at: lunchAt,
        capacity: 4,
        visibility: 'public',
        room_code: 'NTHU26',
        host_id: 'u-mei',
        host_name: 'Mei Chen',
        members: [
          { user_id: 'u-mei', display_name: 'Mei Chen', checked_in: true },
          { user_id: 'me', display_name: 'Alex Lin', checked_in: false },
          { user_id: 'u-kai', display_name: 'Kai Wu', checked_in: false },
        ],
        status: 'open',
        note: 'Sitting near the south entrance tables by Haofu Curry.',
        conversation_id: 'chat-table-1',
      },
      {
        id: 'party-seed-2',
        title: 'Shuimu Dumpling Run',
        canteen_id: CANTEENS[1].id,
        canteen_name: CANTEENS[1].name,
        meal: 'dinner',
        scheduled_at: dinnerAt,
        capacity: 5,
        visibility: 'public',
        room_code: 'SHUIMU',
        host_id: 'u-yuna',
        host_name: 'Yuna Tsai',
        members: [
          { user_id: 'u-yuna', display_name: 'Yuna Tsai', checked_in: false },
          { user_id: 'u-leo', display_name: 'Leo Huang', checked_in: false },
        ],
        status: 'open',
        note: 'Meet in front of FamilyMart Shuimu at 18:10.',
        conversation_id: 'chat-table-2',
      },
      {
        id: 'party-seed-3',
        title: 'Fengyun Healthy Meal Box Crew',
        canteen_id: CANTEENS[2].id,
        canteen_name: CANTEENS[2].name,
        meal: 'dinner',
        scheduled_at: tomorrowDinnerAt,
        capacity: 4,
        visibility: 'public',
        room_code: 'FY1003',
        host_id: 'u-kai',
        host_name: 'Kai Wu',
        members: [{ user_id: 'u-kai', display_name: 'Kai Wu', checked_in: false }],
        status: 'open',
        note: 'Grabbing Tong Shi Corner multigrain boxes on 2F.',
        conversation_id: 'chat-table-3',
      },
    ],
    conversations: [
      {
        id: 'chat-table-1',
        kind: 'table',
        name: 'Post-Lab Curry & Bento Table',
        table_id: 'party-seed-1',
        members: [
          { user_id: 'u-mei', display_name: 'Mei Chen' },
          { user_id: 'me', display_name: 'Alex Lin' },
          { user_id: 'u-kai', display_name: 'Kai Wu' },
        ],
        unread: 1,
        messages: [
          {
            id: 'm-1',
            sender_id: 'u-mei',
            sender_name: 'Mei Chen',
            text: 'Grabbed a 4-person table by the south window!',
            kind: 'text',
            created_at: nowSec - 900,
          },
          {
            id: 'm-2',
            sender_id: 'u-kai',
            sender_name: 'Kai Wu',
            text: 'On my way from Delta Building, 5 mins.',
            kind: 'text',
            created_at: nowSec - 420,
          },
        ],
      },
      {
        id: 'chat-dm-mei',
        kind: 'direct',
        name: 'Mei Chen',
        members: [
          { user_id: 'u-mei', display_name: 'Mei Chen' },
          { user_id: 'me', display_name: 'Alex Lin' },
        ],
        unread: 0,
        messages: [
          {
            id: 'm-3',
            sender_id: 'u-mei',
            sender_name: 'Mei Chen',
            text: 'Did you try the new rosemary chicken box at Fengyun yet?',
            kind: 'text',
            created_at: nowSec - 7200,
          },
        ],
      },
      {
        id: 'chat-req-yuna',
        kind: 'direct',
        name: 'Yuna Tsai',
        members: [
          { user_id: 'u-yuna', display_name: 'Yuna Tsai' },
          { user_id: 'me', display_name: 'Alex Lin' },
        ],
        unread: 1,
        request_pending: true,
        messages: [
          {
            id: 'm-4',
            sender_id: 'u-yuna',
            sender_name: 'Yuna Tsai',
            text: 'Hey! Join our Shuimu Dumpling Run at 6:10pm if you are free.',
            kind: 'text',
            created_at: nowSec - 1800,
          },
        ],
      },
    ],
    claimedQuests: [],
    xp: 120,
  };
}

function loadState(): PersistedState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const parsed = JSON.parse(raw) as PersistedState;
      if (parsed && parsed.user && parsed.plans && parsed.posts && parsed.parties) {
        return parsed;
      }
    }
  } catch {
    // ignore corrupted storage
  }
  return makeSeedState();
}

export type PlannerLinkContext = {
  dishId: number;
  action: 'plan' | 'log';
} | null;

export type FeedLinkContext = {
  dishId: number;
} | null;

type BiteContextValue = {
  state: PersistedState;
  activeTab: TabId;
  setActiveTab: (tab: TabId) => void;
  plannerLink: PlannerLinkContext;
  openPlannerForDish: (dishId: number, action: 'plan' | 'log') => void;
  clearPlannerLink: () => void;
  feedLink: FeedLinkContext;
  openFeedComposerWithDish: (dishId: number) => void;
  clearFeedLink: () => void;
  activeChatId: string | null;
  openChat: (chatId: string) => void;
  toastMessage: string | null;
  showToast: (msg: string) => void;
  toggleTheme: () => void;
  saveDailyPlan: (plan: DailyPlan) => void;
  deleteDailyPlan: (date: string) => void;
  logMeal: (dish: Dish, mealDate: string, actualSpend: number | null) => void;
  removeMealLog: (logId: string) => void;
  createPost: (input: {
    purpose: PostPurpose;
    caption: string;
    visibility: Audience;
    dish?: Dish | null;
    verdict?: Verdict | null;
    pollOptions?: string[];
    imageDataUrl?: string | null;
  }) => void;
  toggleLikePost: (postId: string) => void;
  votePoll: (postId: string, optionId: string) => void;
  addComment: (postId: string, text: string) => void;
  deletePost: (postId: string) => void;
  setPostVisibility: (postId: string, visibility: Audience) => void;
  createParty: (input: {
    title: string;
    canteen_id: number;
    meal: 'lunch' | 'dinner';
    scheduled_at: number;
    capacity: number;
    visibility: 'public' | 'private';
    note: string;
  }) => MealParty;
  joinParty: (partyId: string) => void;
  joinPartyByCode: (code: string) => MealParty | null;
  leaveParty: (partyId: string) => void;
  cancelParty: (partyId: string) => void;
  checkInParty: (partyId: string) => void;
  sendMessage: (conversationId: string, text: string, dish?: Dish) => void;
  acceptMessageRequest: (conversationId: string) => void;
  startDirectChat: (personName: string, personId: string) => string;
  markChatRead: (conversationId: string) => void;
  updateProfile: (displayName: string, bio: string) => void;
  updateAvatar: (look: AvatarLook) => void;
  updatePassport: (passport: FoodPassportData) => void;
  quests: QuestDef[];
  claimQuest: (questId: string) => void;
  level: number;
  resetDemoData: () => void;
};

const BiteContext = createContext<BiteContextValue | null>(null);

export function BiteProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<PersistedState>(loadState);
  const [activeTab, setActiveTab] = useState<TabId>('discover');
  const [plannerLink, setPlannerLink] = useState<PlannerLinkContext>(null);
  const [feedLink, setFeedLink] = useState<FeedLinkContext>(null);
  const [activeChatId, setActiveChatId] = useState<string | null>(null);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', state.theme);
  }, [state.theme]);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch {
      // ignore storage quota
    }
  }, [state]);

  const showToast = useCallback((msg: string) => {
    setToastMessage(msg);
  }, []);

  useEffect(() => {
    if (!toastMessage) return;
    const t = setTimeout(() => setToastMessage(null), 2800);
    return () => clearTimeout(t);
  }, [toastMessage]);

  const toggleTheme = useCallback(() => {
    setState((s) => ({ ...s, theme: s.theme === 'day' ? 'night' : 'day' }));
  }, []);

  const openPlannerForDish = useCallback((dishId: number, action: 'plan' | 'log') => {
    setPlannerLink({ dishId, action });
    setActiveTab('planner');
  }, []);

  const clearPlannerLink = useCallback(() => setPlannerLink(null), []);

  const openFeedComposerWithDish = useCallback((dishId: number) => {
    setFeedLink({ dishId });
    setActiveTab('feed');
  }, []);

  const clearFeedLink = useCallback(() => setFeedLink(null), []);

  const openChat = useCallback((chatId: string) => {
    setActiveChatId(chatId);
    setState((s) => ({
      ...s,
      conversations: s.conversations.map((c) => (c.id === chatId ? { ...c, unread: 0 } : c)),
    }));
    setActiveTab('chat');
  }, []);

  const saveDailyPlan = useCallback((plan: DailyPlan) => {
    setState((s) => ({
      ...s,
      plans: { ...s.plans, [plan.plan_date]: plan },
      xp: s.xp + 15,
    }));
  }, []);

  const deleteDailyPlan = useCallback((date: string) => {
    setState((s) => {
      const next = { ...s.plans };
      delete next[date];
      return { ...s, plans: next };
    });
  }, []);

  const logMeal = useCallback((dish: Dish, mealDate: string, actualSpend: number | null) => {
    const entry: MealLog = {
      id: 'log-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 6),
      dish_id: dish.id,
      dish_name: dish.name,
      canteen_name: dish.canteen.name,
      meal_date: mealDate,
      actual_spend_twd: actualSpend,
      calories_kcal: dish.kcal,
      protein_g: dish.protein_g,
      carbs_g: dish.carb_g,
      fat_g: dish.fat_g,
      nutrition_source: dish.nutrition_source,
      logged_at: Math.floor(Date.now() / 1000),
    };
    setState((s) => ({
      ...s,
      mealLogs: [entry, ...s.mealLogs],
      xp: s.xp + 20,
    }));
  }, []);

  const removeMealLog = useCallback((logId: string) => {
    setState((s) => ({
      ...s,
      mealLogs: s.mealLogs.filter((m) => m.id !== logId),
    }));
  }, []);

  const createPost = useCallback(
    (input: {
      purpose: PostPurpose;
      caption: string;
      visibility: Audience;
      dish?: Dish | null;
      verdict?: Verdict | null;
      pollOptions?: string[];
      imageDataUrl?: string | null;
    }) => {
      const cleanOpts = (input.pollOptions ?? []).map((o) => o.trim()).filter(Boolean);
      const post: Post = {
        id: 'post-' + Date.now().toString(36),
        owner_id: state.user.id,
        author_name: state.user.display_name,
        author_username: state.user.username,
        purpose: input.purpose,
        caption: input.caption.trim(),
        created_at: Math.floor(Date.now() / 1000),
        visibility: input.visibility,
        dish_id: input.dish?.id ?? null,
        dish_name: input.dish?.name ?? null,
        dish_price_twd: input.dish?.price_twd ?? null,
        canteen_name: input.dish?.canteen.name ?? null,
        verdict: input.verdict ?? null,
        image_data_url: input.imageDataUrl ?? null,
        liked_by_me: false,
        likes_count: 0,
        comments: [],
        poll:
          input.purpose === 'poll' && cleanOpts.length >= 2
            ? {
                options: cleanOpts.map((label, idx) => ({ id: `opt-${idx}`, label, votes: 0 })),
                selected_id: null,
              }
            : null,
      };
      setState((s) => ({ ...s, posts: [post, ...s.posts], xp: s.xp + 25 }));
    },
    [state.user]
  );

  const toggleLikePost = useCallback((postId: string) => {
    setState((s) => ({
      ...s,
      posts: s.posts.map((p) =>
        p.id === postId
          ? {
              ...p,
              liked_by_me: !p.liked_by_me,
              likes_count: p.likes_count + (p.liked_by_me ? -1 : 1),
            }
          : p
      ),
    }));
  }, []);

  const votePoll = useCallback((postId: string, optionId: string) => {
    setState((s) => ({
      ...s,
      posts: s.posts.map((p) => {
        if (p.id !== postId || !p.poll) return p;
        const prevSelected = p.poll.selected_id;
        return {
          ...p,
          poll: {
            selected_id: optionId,
            options: p.poll.options.map((o) => ({
              ...o,
              votes: o.votes + (o.id === optionId ? 1 : 0) - (o.id === prevSelected ? 1 : 0),
            })),
          },
        };
      }),
    }));
  }, []);

  const addComment = useCallback(
    (postId: string, text: string) => {
      const trimmed = text.trim();
      if (!trimmed) return;
      setState((s) => ({
        ...s,
        posts: s.posts.map((p) =>
          p.id === postId
            ? {
                ...p,
                comments: [
                  ...p.comments,
                  {
                    id: 'c-' + Date.now().toString(36),
                    author_id: s.user.id,
                    author_name: s.user.display_name,
                    text: trimmed,
                    created_at: Math.floor(Date.now() / 1000),
                  },
                ],
              }
            : p
        ),
      }));
    },
    []
  );

  const deletePost = useCallback((postId: string) => {
    setState((s) => ({ ...s, posts: s.posts.filter((p) => p.id !== postId) }));
  }, []);

  const setPostVisibility = useCallback((postId: string, visibility: Audience) => {
    setState((s) => ({
      ...s,
      posts: s.posts.map((p) => (p.id === postId ? { ...p, visibility } : p)),
    }));
  }, []);

  const createParty = useCallback(
    (input: {
      title: string;
      canteen_id: number;
      meal: 'lunch' | 'dinner';
      scheduled_at: number;
      capacity: number;
      visibility: 'public' | 'private';
      note: string;
    }) => {
      const canteen = CANTEENS.find((c) => c.id === input.canteen_id) ?? CANTEENS[0];
      const roomCode = Math.random().toString(36).substring(2, 8).toUpperCase();
      const id = 'party-' + Date.now().toString(36);
      const convId = 'chat-' + id;
      const party: MealParty = {
        id,
        title: input.title.trim(),
        canteen_id: canteen.id,
        canteen_name: canteen.name,
        meal: input.meal,
        scheduled_at: input.scheduled_at,
        capacity: input.capacity,
        visibility: input.visibility,
        room_code: roomCode,
        host_id: state.user.id,
        host_name: state.user.display_name,
        members: [{ user_id: state.user.id, display_name: state.user.display_name, checked_in: false }],
        status: 'open',
        note: input.note.trim(),
        conversation_id: convId,
      };
      const conv: Conversation = {
        id: convId,
        kind: 'table',
        name: party.title,
        table_id: party.id,
        members: [{ user_id: state.user.id, display_name: state.user.display_name }],
        unread: 0,
        messages: [
          {
            id: 'm-' + Date.now().toString(36),
            sender_id: state.user.id,
            sender_name: state.user.display_name,
            text: `Opened table "${party.title}" at ${canteen.name}.`,
            kind: 'text',
            created_at: Math.floor(Date.now() / 1000),
          },
        ],
      };
      setState((s) => ({
        ...s,
        parties: [party, ...s.parties],
        conversations: [conv, ...s.conversations],
        xp: s.xp + 20,
      }));
      return party;
    },
    [state.user]
  );

  const joinParty = useCallback((partyId: string) => {
    setState((s) => {
      const party = s.parties.find((p) => p.id === partyId);
      if (!party || party.status !== 'open' || party.members.length >= party.capacity) return s;
      if (party.members.some((m) => m.user_id === s.user.id)) return s;
      return {
        ...s,
        parties: s.parties.map((p) =>
          p.id === partyId
            ? { ...p, members: [...p.members, { user_id: s.user.id, display_name: s.user.display_name, checked_in: false }] }
            : p
        ),
        conversations: s.conversations.map((c) =>
          c.id === party.conversation_id && !c.members.some((m) => m.user_id === s.user.id)
            ? { ...c, members: [...c.members, { user_id: s.user.id, display_name: s.user.display_name }] }
            : c
        ),
        xp: s.xp + 15,
      };
    });
  }, []);

  const joinPartyByCode = useCallback(
    (code: string) => {
      const normalized = code.trim().toUpperCase();
      const target = state.parties.find((p) => p.room_code.toUpperCase() === normalized && p.status === 'open');
      if (!target) return null;
      joinParty(target.id);
      return target;
    },
    [state.parties, joinParty]
  );

  const leaveParty = useCallback((partyId: string) => {
    setState((s) => ({
      ...s,
      parties: s.parties.map((p) =>
        p.id === partyId ? { ...p, members: p.members.filter((m) => m.user_id !== s.user.id) } : p
      ),
    }));
  }, []);

  const cancelParty = useCallback((partyId: string) => {
    setState((s) => ({
      ...s,
      parties: s.parties.map((p) => (p.id === partyId ? { ...p, status: 'cancelled' } : p)),
    }));
  }, []);

  const checkInParty = useCallback((partyId: string) => {
    setState((s) => ({
      ...s,
      parties: s.parties.map((p) =>
        p.id === partyId
          ? {
              ...p,
              members: p.members.map((m) => (m.user_id === s.user.id ? { ...m, checked_in: true } : m)),
            }
          : p
      ),
      xp: s.xp + 30,
    }));
  }, []);

  const sendMessage = useCallback((conversationId: string, text: string, dish?: Dish) => {
    const trimmed = text.trim();
    if (!trimmed && !dish) return;
    setState((s) => ({
      ...s,
      conversations: s.conversations.map((c) =>
        c.id === conversationId
          ? {
              ...c,
              request_pending: false,
              unread: 0,
              messages: [
                ...c.messages,
                {
                  id: 'm-' + Date.now().toString(36) + '-' + Math.random().toString(36).slice(2, 5),
                  sender_id: s.user.id,
                  sender_name: s.user.display_name,
                  text: dish ? `${dish.name} · NT$ ${dish.price_twd}` : trimmed,
                  kind: dish ? 'dish' : 'text',
                  dish_id: dish?.id,
                  created_at: Math.floor(Date.now() / 1000),
                },
              ],
            }
          : c
      ),
    }));
  }, []);

  const acceptMessageRequest = useCallback((conversationId: string) => {
    setState((s) => ({
      ...s,
      conversations: s.conversations.map((c) =>
        c.id === conversationId ? { ...c, request_pending: false, unread: 0 } : c
      ),
    }));
  }, []);

  const startDirectChat = useCallback(
    (personName: string, personId: string) => {
      const existing = state.conversations.find(
        (c) => c.kind === 'direct' && c.members.some((m) => m.user_id === personId)
      );
      if (existing) {
        setActiveChatId(existing.id);
        return existing.id;
      }
      const id = 'chat-dm-' + Date.now().toString(36);
      const conv: Conversation = {
        id,
        kind: 'direct',
        name: personName,
        members: [
          { user_id: personId, display_name: personName },
          { user_id: state.user.id, display_name: state.user.display_name },
        ],
        unread: 0,
        messages: [],
      };
      setState((s) => ({ ...s, conversations: [conv, ...s.conversations] }));
      setActiveChatId(id);
      return id;
    },
    [state.conversations, state.user]
  );

  const markChatRead = useCallback((conversationId: string) => {
    setState((s) => ({
      ...s,
      conversations: s.conversations.map((c) => (c.id === conversationId ? { ...c, unread: 0 } : c)),
    }));
  }, []);

  const updateProfile = useCallback((displayName: string, bio: string) => {
    setState((s) => ({
      ...s,
      user: { ...s.user, display_name: displayName.trim() || s.user.display_name, bio: bio.trim() },
    }));
  }, []);

  const updateAvatar = useCallback((look: AvatarLook) => {
    setState((s) => ({ ...s, avatar: look }));
  }, []);

  const updatePassport = useCallback((passport: FoodPassportData) => {
    setState((s) => ({ ...s, passport }));
  }, []);

  const quests = useMemo<QuestDef[]>(() => {
    const today = taipeiToday();
    const todayLogs = state.mealLogs.filter((m) => m.meal_date === today).length;
    const todayPlans = state.plans[today] ? 1 : 0;
    const myPosts = state.posts.filter((p) => p.owner_id === state.user.id).length;
    const myTables = state.parties.filter(
      (p) => p.status === 'open' && p.members.some((m) => m.user_id === state.user.id)
    ).length;

    return [
      {
        id: 'q-log-meal',
        title: 'Log a campus meal',
        description: 'Record what you ate in your private journal today.',
        progress: Math.min(1, todayLogs),
        target: 1,
        xp: 40,
        claimed: state.claimedQuests.includes('q-log-meal'),
      },
      {
        id: 'q-plan-day',
        title: 'Save a daily receipt plan',
        description: 'Build and save a meal plan inside your budget.',
        progress: Math.min(1, todayPlans),
        target: 1,
        xp: 35,
        claimed: state.claimedQuests.includes('q-plan-day'),
      },
      {
        id: 'q-table-or-post',
        title: 'Join a table or post a tray',
        description: 'Share a campus food note or sit at an open table.',
        progress: Math.min(1, myPosts + myTables > 0 ? 1 : 0),
        target: 1,
        xp: 50,
        claimed: state.claimedQuests.includes('q-table-or-post'),
      },
    ];
  }, [state.mealLogs, state.plans, state.posts, state.parties, state.user.id, state.claimedQuests]);

  const claimQuest = useCallback(
    (questId: string) => {
      const q = quests.find((item) => item.id === questId);
      if (!q || q.progress < q.target || q.claimed) return;
      setState((s) => ({
        ...s,
        claimedQuests: [...s.claimedQuests, questId],
        xp: s.xp + q.xp,
      }));
      showToast(`Claimed +${q.xp} CP!`);
    },
    [quests, showToast]
  );

  const level = Math.floor(state.xp / 100) + 1;

  const resetDemoData = useCallback(() => {
    const fresh = makeSeedState();
    setState(fresh);
    showToast('Demo campus data restored.');
  }, [showToast]);

  const value: BiteContextValue = {
    state,
    activeTab,
    setActiveTab,
    plannerLink,
    openPlannerForDish,
    clearPlannerLink,
    feedLink,
    openFeedComposerWithDish,
    clearFeedLink,
    activeChatId,
    openChat,
    toastMessage,
    showToast,
    toggleTheme,
    saveDailyPlan,
    deleteDailyPlan,
    logMeal,
    removeMealLog,
    createPost,
    toggleLikePost,
    votePoll,
    addComment,
    deletePost,
    setPostVisibility,
    createParty,
    joinParty,
    joinPartyByCode,
    leaveParty,
    cancelParty,
    checkInParty,
    sendMessage,
    acceptMessageRequest,
    startDirectChat,
    markChatRead,
    updateProfile,
    updateAvatar,
    updatePassport,
    quests,
    claimQuest,
    level,
    resetDemoData,
  };

  return <BiteContext.Provider value={value}>{children}</BiteContext.Provider>;
}

export function useBite() {
  const ctx = useContext(BiteContext);
  if (!ctx) throw new Error('useBite must be used within BiteProvider');
  return ctx;
}
