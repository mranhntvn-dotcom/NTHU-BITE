import { cleanLabel, dishPhotoUrl, shopPhotoUrlForDish } from '../data/catalog';
import { useBite } from '../state/BiteContext';
import type { Dish } from '../types';
import { BiteSheet, DishArt, ReceiptLine, ReceiptRule } from './BiteUI';

export function DishSheet({
  dish,
  visible,
  onClose,
}: {
  dish: Dish;
  visible: boolean;
  onClose: () => void;
}) {
  const { openPlannerForDish, openFeedComposerWithDish } = useBite();
  const name = cleanLabel(dish.name);
  const canteenName = cleanLabel(dish.canteen.name);
  const dishPhoto = dishPhotoUrl(dish);
  const storefront = shopPhotoUrlForDish(dish.name);

  const nutrients = [
    { label: 'Energy', value: dish.kcal, unit: 'kcal' },
    { label: 'Protein', value: dish.protein_g, unit: 'g' },
    { label: 'Carbs', value: dish.carb_g, unit: 'g' },
    { label: 'Fat', value: dish.fat_g, unit: 'g' },
  ];

  return (
    <BiteSheet
      receipt
      title={`BITE · ${canteenName}`}
      visible={visible}
      onClose={onClose}
      footer={
        <>
          <button
            type="button"
            className="bite-btn primary"
            disabled={!dish.available}
            onClick={() => {
              onClose();
              openPlannerForDish(dish.id, 'plan');
            }}
          >
            Plan this dish
          </button>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <button
              type="button"
              className="bite-btn"
              style={{ flex: 1 }}
              disabled={!dish.available}
              onClick={() => {
                onClose();
                openPlannerForDish(dish.id, 'log');
              }}
            >
              I ate this · log a meal
            </button>
            <button
              type="button"
              className="bite-btn"
              style={{ flex: 1 }}
              onClick={() => {
                onClose();
                openFeedComposerWithDish(dish.id);
              }}
            >
              Post about it
            </button>
          </div>
        </>
      }
    >
      {(dishPhoto || storefront) && (
        <img
          src={dishPhoto ?? storefront!}
          alt={name}
          style={{
            width: '100%',
            height: 168,
            objectFit: 'cover',
            borderRadius: 10,
            border: '2px solid var(--ink)',
          }}
        />
      )}

      <div className="font-mono" style={{ fontSize: 12, color: 'var(--ink-soft)' }}>
        {dish.canteen.area} · {dish.diet}
        {dish.tags.length > 0 ? ` · ${dish.tags.join(' · ')}` : ''}
      </div>

      <hr className="bite-receipt-rule" />
      <ReceiptLine
        leading={<DishArt dish={dish} size={48} />}
        name={name}
        sub={dish.description || undefined}
        amount={`NT$ ${dish.price_twd}`}
      />
      <hr className="bite-receipt-rule" />

      <div className="font-mono" style={{ fontWeight: 700, fontSize: 13, letterSpacing: 1.5 }}>
        NUTRITION · {dish.nutrition_source ? dish.nutrition_source.toUpperCase() : 'CATALOG ESTIMATE'}
      </div>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
        {nutrients.map((item) => (
          <div key={item.label} style={{ display: 'flex', justifyContent: 'space-between' }}>
            <span className="font-mono" style={{ fontSize: 13 }}>
              {item.label.toUpperCase()}
            </span>
            <span
              className="font-mono"
              style={{ fontWeight: 700, fontSize: 13, color: item.value == null ? 'var(--ink-soft)' : 'var(--ink)' }}
            >
              {item.value == null ? '—' : `${item.value} ${item.unit}`}
            </span>
          </div>
        ))}
      </div>

      <ReceiptRule />
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
        <span className="font-mono" style={{ fontWeight: 700, fontSize: 15, letterSpacing: 1 }}>
          TOTAL
        </span>
        <span className="font-mono" style={{ fontWeight: 700, fontSize: 22 }}>
          NT$ {dish.price_twd}
        </span>
      </div>
      <div className="font-mono" style={{ fontSize: 11, color: 'var(--ink-soft)', lineHeight: 1.5 }}>
        SOURCE: {dish.source}
        <br />
        Missing values stay unknown.
      </div>
    </BiteSheet>
  );
}
