import type { Appearance, AppearanceInput, Outfit } from '../../api/character';

type Snapshot = {
  draft: Appearance; dirty: boolean; busy: boolean; confirmDiscard: boolean;
  status: 'idle' | 'saving' | 'saved' | 'outfit'; error: string; needsRevision: boolean;
};
const copy = (value: Appearance): Appearance => JSON.parse(JSON.stringify(value));
// Compare editable fields, not server metadata or the derived normalized height.
const fingerprint = ({ revision: _revision, model_id: _model, body, ...look }: Appearance) => {
  const { height: _height, ...editableBody } = body;
  return JSON.stringify({ ...look, body: editableBody });
};
const message = (error: unknown) => error instanceof Error ? error.message : 'Could not update your avatar. Please try again.';

/** One opening owns one snapshot. All writes share a synchronous lock, before React renders. */
export function createStudioSession(value: Appearance) {
  let baseline = copy(value);
  let snapshot: Snapshot = { draft: copy(value), dirty: false, busy: false, confirmDiscard: false, status: 'idle', error: '', needsRevision: false };
  const listeners = new Set<() => void>();
  function update(patch: Partial<Snapshot>) {
    snapshot = { ...snapshot, ...patch };
    snapshot.dirty = fingerprint(snapshot.draft) !== fingerprint(baseline);
    listeners.forEach(listener => listener());
  }
  async function synchronize(refresh?: () => Promise<Appearance>) {
    if (!snapshot.needsRevision) return;
    if (!refresh) throw new Error('Reconnect to refresh your avatar before saving.');
    const fresh = await refresh();
    if (fingerprint(fresh) !== fingerprint(baseline)) {
      throw new Error('Your avatar changed elsewhere. Discard this draft, leave Profile and return to load the saved look.');
    }
    baseline = { ...baseline, revision: fresh.revision };
    update({ draft: { ...snapshot.draft, revision: fresh.revision }, needsRevision: false });
  }
  function apply(outfit: Outfit) {
    update({ draft: { ...snapshot.draft, ...outfit, body: { ...snapshot.draft.body, ...outfit.body } },
      status: snapshot.status === 'saved' ? 'idle' : snapshot.status, error: '' });
  }
  return {
    getSnapshot: () => snapshot,
    subscribe(listener: () => void) { listeners.add(listener); return () => { listeners.delete(listener); }; },
    change(change: (draft: Appearance) => Appearance) {
      if (!snapshot.busy && !snapshot.confirmDiscard) update({ draft: change(snapshot.draft), status: 'idle', error: '' });
    },
    undo() {
      if (!snapshot.busy) update({ draft: copy(baseline), status: 'idle', error: '', confirmDiscard: false });
    },
    requestClose() {
      if (snapshot.busy) return false;
      if (!snapshot.dirty) return true;
      update({ confirmDiscard: true }); return false;
    },
    keepEditing() { update({ confirmDiscard: false }); },
    async save(write: (input: AppearanceInput) => Promise<Appearance>, heightCm: number, refresh?: () => Promise<Appearance>) {
      if (snapshot.busy || !snapshot.dirty || snapshot.confirmDiscard) return null;
      update({ busy: true, status: 'saving', error: '', needsRevision: snapshot.needsRevision || !!refresh });
      try {
        await synchronize(refresh);
        const { model_id: _model, body, ...rest } = snapshot.draft;
        const saved = await write({ ...rest, body: { width: body.width, head: body.head, proportions: body.proportions, height_cm: heightCm } });
        baseline = copy(saved);
        update({ draft: copy(saved), status: 'saved' });
        return saved;
      } catch (error) { update({ error: message(error), status: 'idle' }); return null; }
      finally { update({ busy: false }); }
    },
    /** A refresh is supplied only for slot writes; decoding is read-only. */
    async runOutfit(task: (apply: (outfit: Outfit) => void) => Promise<unknown>, refresh?: () => Promise<Appearance>) {
      if (snapshot.busy || snapshot.confirmDiscard) return false;
      update({ busy: true, status: 'outfit', error: '', needsRevision: snapshot.needsRevision || !!refresh });
      let failure: unknown;
      try { await task(apply); } catch (error) { failure = error; }
      try { if (refresh) await synchronize(refresh); } catch (error) { failure = failure ?? error; }
      update({ busy: false, status: 'idle', error: failure ? message(failure) : '' });
      return !failure;
    },
    applyOutfit(outfit: Outfit) { if (!snapshot.busy && !snapshot.confirmDiscard) apply(outfit); },
  };
}
