"""
Seed script: tạo dữ liệu mẫu cho drawing_app
Chạy: python seed.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import uuid
from datetime import datetime, timedelta
import bcrypt
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from app.models import Base, User, Drawing, DrawingPoint, TextItem

# ──── helpers ────

def gen_id() -> str:
    return str(uuid.uuid4())

def hash_pw(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def ago(days: int = 0, hours: int = 0) -> datetime:
    return datetime.utcnow() - timedelta(days=days, hours=hours)

# ──── seed data definitions ────

USERS = [
    {
        "id": gen_id(),
        "username": "admin",
        "email": "admin@drawapp.com",
        "password": "admin123",
        "display_name": "Admin",
    },
    {
        "id": gen_id(),
        "username": "hoang_an",
        "email": "hoanган@example.com",
        "password": "password123",
        "display_name": "Hoàng An",
    },
    {
        "id": gen_id(),
        "username": "minh_tu",
        "email": "minhtu@example.com",
        "password": "password123",
        "display_name": "Minh Tú",
    },
]


def build_drawings(users: list[User]) -> list[dict]:
    u0, u1, u2 = users[0].id, users[1].id, users[2].id
    return [
        # ── User 0 drawings ──
        {
            "id": gen_id(), "user_id": u0, "name": "Phong cảnh mùa xuân",
            "canvas_width": 400.0, "canvas_height": 700.0,
            "background_color": "#FFFDE7", "is_public": True,
            "created_at": ago(10), "updated_at": ago(10),
        },
        {
            "id": gen_id(), "user_id": u0, "name": "Chân dung tự hoạ",
            "canvas_width": 400.0, "canvas_height": 700.0,
            "background_color": "#FFFFFF", "is_public": False,
            "created_at": ago(8), "updated_at": ago(7),
        },
        {
            "id": gen_id(), "user_id": u0, "name": "Hoa hướng dương",
            "canvas_width": 400.0, "canvas_height": 700.0,
            "background_color": "#FFF8E1", "is_public": True,
            "created_at": ago(6), "updated_at": ago(6),
        },
        # ── User 1 drawings ──
        {
            "id": gen_id(), "user_id": u1, "name": "Biển chiều hoàng hôn",
            "canvas_width": 400.0, "canvas_height": 700.0,
            "background_color": "#E3F2FD", "is_public": True,
            "created_at": ago(5), "updated_at": ago(5),
        },
        {
            "id": gen_id(), "user_id": u1, "name": "Ngôi nhà nhỏ",
            "canvas_width": 400.0, "canvas_height": 700.0,
            "background_color": "#F3E5F5", "is_public": False,
            "created_at": ago(4), "updated_at": ago(3),
        },
        # ── User 2 drawings ──
        {
            "id": gen_id(), "user_id": u2, "name": "Cây cầu vồng",
            "canvas_width": 400.0, "canvas_height": 700.0,
            "background_color": "#E8F5E9", "is_public": True,
            "created_at": ago(3), "updated_at": ago(2),
        },
        {
            "id": gen_id(), "user_id": u2, "name": "Bầu trời đêm",
            "canvas_width": 400.0, "canvas_height": 700.0,
            "background_color": "#1A237E", "is_public": True,
            "created_at": ago(2), "updated_at": ago(1),
        },
        {
            "id": gen_id(), "user_id": u2, "name": "Phác thảo ý tưởng",
            "canvas_width": 400.0, "canvas_height": 700.0,
            "background_color": "#FFFFFF", "is_public": False,
            "created_at": ago(1), "updated_at": ago(0, hours=2),
        },
    ]


def build_points(drawing_id: str, strokes: list[list[tuple]]) -> list[dict]:
    """strokes: list of strokes, each stroke is list of (x, y, color, width, is_eraser)"""
    points = []
    sort_order = 0
    for stroke in strokes:
        for x, y, color, width, is_eraser in stroke:
            points.append({
                "drawing_id": drawing_id,
                "offset_x": x, "offset_y": y,
                "stroke_width": width, "color": color,
                "is_eraser": is_eraser, "is_separator": False,
                "sort_order": sort_order,
            })
            sort_order += 1
        # separator between strokes
        points.append({
            "drawing_id": drawing_id,
            "offset_x": 0.0, "offset_y": 0.0,
            "stroke_width": 1.0, "color": "#000000",
            "is_eraser": False, "is_separator": True,
            "sort_order": sort_order,
        })
        sort_order += 1
    return points


def get_points_for_drawing(idx: int, drawing_id: str) -> list[dict]:
    """Return sample strokes for each drawing index."""
    samples = [
        # 0 – Phong cảnh mùa xuân: horizon line + sun circle + tree trunk + grass
        [
            [(50+i*10, 300, "#4CAF50", 3.0, False) for i in range(35)],               # ground
            [(200, 300-i*5, "#795548", 5.0, False) for i in range(20)],               # trunk
            [(180+i*3, 200, "#388E3C", 6.0, False) for i in range(15)],               # leaves top
            [(350, 80+i*3, "#FFC107", 2.0, False) for i in range(12)],                # sun rays
        ],
        # 1 – Chân dung tự hoạ: oval face + eyes + mouth
        [
            [(200+int(60*__import__('math').cos(i*0.3)), 250+int(80*__import__('math').sin(i*0.3)), "#FFCCBC", 4.0, False) for i in range(22)],
            [(170, 230, "#424242", 3.0, False), (175, 230, "#424242", 3.0, False), (180, 230, "#424242", 3.0, False)],
            [(220, 230, "#424242", 3.0, False), (225, 230, "#424242", 3.0, False), (230, 230, "#424242", 3.0, False)],
            [(185+i*3, 280, "#E57373", 2.0, False) for i in range(11)],
        ],
        # 2 – Hoa hướng dương: petals + center
        [
            [(200+int(50*__import__('math').cos(i*0.5)), 300+int(50*__import__('math').sin(i*0.5)), "#FFC107", 5.0, False) for i in range(14)],
            [(200+int(25*__import__('math').cos(i*0.4)), 300+int(25*__import__('math').sin(i*0.4)), "#795548", 8.0, False) for i in range(17)],
            [(200, 300+i*8, "#4CAF50", 4.0, False) for i in range(20)],              # stem
        ],
        # 3 – Biển chiều hoàng hôn: waves + sun
        [
            [(i*12, 400+int(15*__import__('math').sin(i*0.8)), "#1565C0", 3.0, False) for i in range(34)],
            [(i*12, 430+int(12*__import__('math').sin(i*0.8+1)), "#1976D2", 2.0, False) for i in range(34)],
            [(200+int(40*__import__('math').cos(i*0.4)), 150+int(40*__import__('math').sin(i*0.4)), "#FF6F00", 6.0, False) for i in range(17)],
        ],
        # 4 – Ngôi nhà nhỏ: house outline
        [
            [(100, 400), (300, 400), (300, 250), (100, 250), (100, 400)],
            [(100, 250), (200, 150), (300, 250)],
            [(170, 400), (170, 300), (230, 300), (230, 400)],
            [(120, 280), (160, 280), (160, 320), (120, 320), (120, 280)],
        ],
        # 5 – Cây cầu vồng: arches
        [
            [(100+i*5, 400-int(120*__import__('math').sin(i*0.12)), "#F44336", 4.0, False) for i in range(40)],
            [(110+i*5, 400-int(110*__import__('math').sin(i*0.12)), "#FF9800", 4.0, False) for i in range(38)],
            [(120+i*5, 400-int(100*__import__('math').sin(i*0.12)), "#FFEB3B", 4.0, False) for i in range(36)],
            [(130+i*5, 400-int(90*__import__('math').sin(i*0.12)), "#4CAF50", 4.0, False) for i in range(34)],
            [(140+i*5, 400-int(80*__import__('math').sin(i*0.12)), "#2196F3", 4.0, False) for i in range(32)],
        ],
        # 6 – Bầu trời đêm: stars + moon
        [
            [(50+i*40+int(10*__import__('math').sin(i)), 80+i*30+int(8*__import__('math').cos(i*1.5)), "#FFFFFF", 2.0, False) for i in range(15)],
            [(320+int(35*__import__('math').cos(i*0.4)), 100+int(35*__import__('math').sin(i*0.4)), "#FFF9C4", 4.0, False) for i in range(17)],
        ],
        # 7 – Phác thảo ý tưởng: freehand scribbles
        [
            [(80+i*6, 200+int(30*__import__('math').sin(i*0.5)), "#212121", 2.0, False) for i in range(40)],
            [(60+i*5, 350+int(20*__import__('math').cos(i*0.7)), "#212121", 2.0, False) for i in range(40)],
        ],
    ]

    raw = samples[idx % len(samples)]
    # normalise: strokes in samples[4] use plain tuples without color/width
    normalised = []
    for stroke in raw:
        norm_stroke = []
        for pt in stroke:
            if len(pt) == 5:
                norm_stroke.append(pt)
            else:
                norm_stroke.append((pt[0], pt[1], "#212121", 3.0, False))
        normalised.append(norm_stroke)

    return build_points(drawing_id, normalised)


def get_text_items_for_drawing(idx: int, drawing_id: str) -> list[dict]:
    texts = [
        [{"offset_x": 50, "offset_y": 50, "text": "Phong cảnh mùa xuân", "color": "#388E3C", "font_size": 22, "is_emoji": False, "sort_order": 0}],
        [{"offset_x": 140, "offset_y": 130, "text": "Tự hoạ", "color": "#5D4037", "font_size": 20, "is_emoji": False, "sort_order": 0}],
        [{"offset_x": 155, "offset_y": 140, "text": "🌻", "color": "#FFC107", "font_size": 36, "is_emoji": True, "sort_order": 0},
         {"offset_x": 140, "offset_y": 480, "text": "Hoa hướng dương", "color": "#F57F17", "font_size": 18, "is_emoji": False, "sort_order": 1}],
        [{"offset_x": 120, "offset_y": 60, "text": "🌅 Hoàng hôn trên biển", "color": "#FF6F00", "font_size": 18, "is_emoji": False, "sort_order": 0}],
        [{"offset_x": 120, "offset_y": 420, "text": "Ngôi nhà nhỏ xinh", "color": "#6A1B9A", "font_size": 16, "is_emoji": False, "sort_order": 0}],
        [{"offset_x": 80, "offset_y": 420, "text": "🌈", "color": "#F44336", "font_size": 40, "is_emoji": True, "sort_order": 0}],
        [{"offset_x": 60, "offset_y": 50, "text": "✨ Bầu trời đêm ✨", "color": "#FFFFFF", "font_size": 20, "is_emoji": False, "sort_order": 0}],
        [{"offset_x": 50, "offset_y": 550, "text": "Phác thảo ý tưởng...", "color": "#9E9E9E", "font_size": 16, "is_emoji": False, "sort_order": 0}],
    ]
    items = texts[idx % len(texts)]
    for item in items:
        item["drawing_id"] = drawing_id
    return items


# ──── main ────

def seed():
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()

    try:
        # skip if already seeded
        if db.query(User).count() > 0:
            print("Database already has data. Skipping seed.")
            print("To re-seed, run: python seed.py --force")
            if "--force" not in sys.argv:
                return
            print("Force mode: clearing existing data...")
            db.query(TextItem).delete()
            db.query(DrawingPoint).delete()
            db.query(Drawing).delete()
            db.query(User).delete()
            db.commit()

        # ── users ──
        print("Seeding users...")
        user_objects = []
        for u in USERS:
            user = User(
                id=u["id"],
                username=u["username"],
                email=u["email"],
                hashed_password=hash_pw(u["password"]),
                display_name=u["display_name"],
                created_at=ago(15),
                updated_at=ago(15),
            )
            db.add(user)
            user_objects.append(user)
        db.commit()
        print(f"  Created {len(user_objects)} users")

        # ── drawings & points & text_items ──
        print("Seeding drawings, points, and text items...")
        drawing_defs = build_drawings(user_objects)
        total_points = 0
        total_texts = 0

        for idx, d in enumerate(drawing_defs):
            drawing = Drawing(
                id=d["id"],
                user_id=d["user_id"],
                name=d["name"],
                canvas_width=d["canvas_width"],
                canvas_height=d["canvas_height"],
                background_color=d["background_color"],
                is_public=d["is_public"],
                created_at=d["created_at"],
                updated_at=d["updated_at"],
            )
            db.add(drawing)
            db.flush()

            # drawing points
            for p in get_points_for_drawing(idx, d["id"]):
                db.add(DrawingPoint(**p))
                total_points += 1

            # text items
            for t in get_text_items_for_drawing(idx, d["id"]):
                db.add(TextItem(**t))
                total_texts += 1

        db.commit()
        print(f"  Created {len(drawing_defs)} drawings")
        print(f"  Created {total_points} drawing points")
        print(f"  Created {total_texts} text items")

        print("\nSeed completed successfully!")
        print("\nTest accounts:")
        for u in USERS:
            print(f"  username: {u['username']:<12}  password: {u['password']}")

    except Exception as e:
        db.rollback()
        print(f"Error during seed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
