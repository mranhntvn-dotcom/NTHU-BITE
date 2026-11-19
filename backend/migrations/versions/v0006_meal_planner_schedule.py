"""Add dish nutrition and daily meal plan scheduling.

Allows server-side multi-objective optimization (budget, target calories,
protein/nutrition focus, and end-of-month survival mode) and Google Calendar-style
daily plan scheduling under Asia/Taipei timezone.
"""
from alembic import op

revision = "0006"
down_revision = "0005"
branch_labels = None
depends_on = None


def upgrade():
    op.execute(
        "CREATE TABLE dish_nutritions ("
        "dish_id INTEGER PRIMARY KEY NOT NULL REFERENCES dishes(id) ON DELETE CASCADE, "
        "kcal INTEGER NOT NULL CHECK (kcal BETWEEN 1 AND 5000), "
        "protein_g REAL NOT NULL CHECK (protein_g >= 0), "
        "carb_g REAL NOT NULL CHECK (carb_g >= 0), "
        "fat_g REAL NOT NULL CHECK (fat_g >= 0), "
        "is_demo BOOLEAN NOT NULL DEFAULT 1)"
    )
    op.execute(
        "CREATE TABLE daily_plans ("
        "id VARCHAR(36) PRIMARY KEY NOT NULL, "
        "user_id VARCHAR(36) NOT NULL REFERENCES users(id) ON DELETE CASCADE, "
        "plan_date VARCHAR(10) NOT NULL, "
        "budget_twd INTEGER NOT NULL, "
        "total_twd INTEGER NOT NULL, "
        "total_kcal INTEGER, "
        "total_protein_g REAL, "
        "total_carb_g REAL, "
        "total_fat_g REAL, "
        "mode VARCHAR(32) NOT NULL DEFAULT 'balanced', "
        "meal_slots JSON NOT NULL DEFAULT '[]', "
        "created_at INTEGER NOT NULL, "
        "updated_at INTEGER NOT NULL, "
        "CONSTRAINT uq_daily_plans_user_date UNIQUE (user_id, plan_date))"
    )
    op.create_index("ix_daily_plans_user_date", "daily_plans", ["user_id", "plan_date"])

    # Seed demo nutrition for existing demo dishes safely
    op.execute(
        "INSERT INTO dish_nutritions (dish_id, kcal, protein_g, carb_g, fat_g, is_demo) "
        "SELECT id, 350, 7.0, 68.0, 4.0, 1 FROM dishes WHERE id = 1 UNION ALL "
        "SELECT id, 480, 15.0, 75.0, 12.0, 1 FROM dishes WHERE id = 2 UNION ALL "
        "SELECT id, 650, 32.0, 58.0, 28.0, 1 FROM dishes WHERE id = 3 UNION ALL "
        "SELECT id, 250, 5.0, 45.0, 3.0, 1 FROM dishes WHERE id = 4"
    )


def downgrade():
    op.drop_table("daily_plans")
    op.drop_table("dish_nutritions")
