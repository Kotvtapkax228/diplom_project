from __future__ import annotations
import numpy as np
import pandas as pd
from datetime import datetime, timezone
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize


# -----------------------------
# Конфігурація та утиліти
# -----------------------------

def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def safe_lower(s: Optional[str]) -> str:
    return (s or "").strip().lower()


def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


EVENT_WEIGHTS: Dict[str, float] = {
    "view": 0.2,
    "like": 0.6,
    "comment": 0.8,
    "share": 1.0,
    "save": 0.9,
}


# -----------------------------
# Моделі API
# -----------------------------

class AudienceEvent(BaseModel):
    platform: str = Field(..., examples=["instagram", "tiktok", "youtube"])
    author_id: str = Field(..., examples=["author_123"])
    audience_id: str = Field(..., examples=["aud_42"])
    event_type: str = Field(..., examples=["view", "like", "comment", "share", "save"])
    content_text: str = Field(..., description="Текст посту або розшифровка контенту")
    timestamp: Optional[datetime] = Field(None, description="UTC timestamp")


class ThemeCatalogItem(BaseModel):
    theme_id: str
    title: str
    description: str


class RecommendationRequest(BaseModel):
    author_id: str
    top_k: int = Field(10, ge=1, le=30)
    candidate_themes: Optional[List[ThemeCatalogItem]] = None
    use_clustering: bool = Field(True, description="Використовувати кластеризацію")
    recency_half_life_hours: float = Field(48.0, ge=1.0, le=720.0)


class RecommendationItem(BaseModel):
    theme_id: str
    title: str
    score: float
    explain_terms: List[str] = Field(default_factory=list)


class RecommendationResponse(BaseModel):
    author_id: str
    generated_at: datetime
    items: List[RecommendationItem]
    diagnostics: Dict[str, str] = Field(default_factory=dict)


# -----------------------------
# Сховище (демо, в пам’яті)
# -----------------------------

@dataclass
class StoredEvent:
    platform: str
    author_id: str
    audience_id: str
    event_type: str
    content_text: str
    timestamp: datetime


class InMemoryStore:
    def __init__(self) -> None:
        self.events: List[StoredEvent] = []

    def add_event(self, e: AudienceEvent) -> None:
        ts = e.timestamp or utc_now()
        self.events.append(
            StoredEvent(
                platform=safe_lower(e.platform),
                author_id=e.author_id.strip(),
                audience_id=e.audience_id.strip(),
                event_type=safe_lower(e.event_type),
                content_text=e.content_text.strip(),
                timestamp=ts.astimezone(timezone.utc),
            )
        )

    def events_by_author(self, author_id: str) -> List[StoredEvent]:
        author_id = author_id.strip()
        return [e for e in self.events if e.author_id == author_id]


store = InMemoryStore()


# -----------------------------
# Ядро рекомендацій
# -----------------------------

class RecommenderCore:
    def __init__(self) -> None:
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            max_features=6000,
            ngram_range=(1, 2),
            stop_words=None
        )

    @staticmethod
    def _event_weight(event_type: str) -> float:
        return EVENT_WEIGHTS.get(event_type, 0.1)

    @staticmethod
    def _recency_weight(ts: datetime, half_life_hours: float) -> float:
        age_sec = (utc_now() - ts).total_seconds()
        half_life_sec = half_life_hours * 3600.0
        return float(0.5 ** (age_sec / half_life_sec))

    def _build_audience_profile(
            self,
            events: List[StoredEvent],
            half_life_hours: float,
            use_clustering: bool,
    ) -> Tuple[np.ndarray, List[str], Dict[str, float]]:

        if not events:
            raise ValueError("Немає подій для формування профілю")

        texts = [e.content_text for e in events]
        X = self.vectorizer.fit_transform(texts)
        X = normalize(X, norm="l2", axis=1)

        weights = np.array([
            self._event_weight(e.event_type) * self._recency_weight(e.timestamp, half_life_hours)
            for e in events
        ], dtype=np.float64)

        if weights.sum() <= 0:
            weights = np.ones_like(weights)

        weights = weights / weights.sum()

        # Базовий профіль (зважений середній вектор)
        profile = (X.T @ weights).T
        if hasattr(profile, "toarray"): profile = profile.toarray()
        profile = normalize(profile.reshape(1, -1), norm="l2", axis=1).flatten()

        diag: Dict[str, float] = {
            "events_count": float(len(events)),
            "unique_audience": float(len({e.audience_id for e in events})),
            "avg_weight": float(weights.mean()),
        }

        if use_clustering and len(events) >= 10:
            k = int(clamp(round(np.sqrt(len(events))), 2, 8))
            km = KMeans(n_clusters=k, n_init="auto", random_state=42)
            labels = km.fit_predict(X)

            cluster_profiles = []
            cluster_weights = []
            for c in range(k):
                idx = np.where(labels == c)[0]
                if idx.size == 0: continue
                w_c = weights[idx]
                w_c = w_c / (w_c.sum() if w_c.sum() > 0 else 1.0)
                prof_c = (X[idx].T @ w_c).T
                if hasattr(prof_c, "toarray"): prof_c = prof_c.toarray()
                prof_c = normalize(prof_c.reshape(1, -1), norm="l2", axis=1).flatten()
                cluster_profiles.append(prof_c)
                cluster_weights.append(float(weights[idx].sum()))

            if cluster_profiles:
                cw_np = np.array(cluster_weights)
                cw_np /= cw_np.sum()
                profile = np.average(np.vstack(cluster_profiles), axis=0, weights=cw_np)
                profile = profile / (np.linalg.norm(profile) + 1e-12)
                diag["clusters_k"] = float(k)

        return profile, texts, diag

    def _vectorize_themes(self, themes: List[ThemeCatalogItem]) -> np.ndarray:
        theme_texts = [f"{t.title}. {t.description}" for t in themes]
        T = self.vectorizer.transform(theme_texts)
        T = normalize(T, norm="l2", axis=1)
        return T.toarray() if hasattr(T, "toarray") else T

    def recommend(
            self,
            events: List[StoredEvent],
            themes: List[ThemeCatalogItem],
            top_k: int,
            half_life_hours: float,
            use_clustering: bool,
    ) -> Tuple[List[Tuple[int, float]], List[str], Dict[str, float]]:

        profile, _, diag = self._build_audience_profile(events, half_life_hours, use_clustering)
        T = self._vectorize_themes(themes)

        scores = (T @ profile).astype(np.float64)
        length_penalty = np.array([min(1.0, (len(t.description) + len(t.title)) / 80.0) for t in themes])
        scores = scores * length_penalty

        idx_sorted = np.argsort(-scores)[:top_k]
        ranked = [(int(i), float(scores[i])) for i in idx_sorted]

        feature_names = np.array(self.vectorizer.get_feature_names_out())
        top_terms_idx = np.argsort(-profile)[:12]
        explain_terms = [str(feature_names[i]) for i in top_terms_idx if profile[i] > 0][:10]

        diag["themes_count"] = float(len(themes))
        diag["top_score"] = float(ranked[0][1]) if ranked else 0.0
        return ranked, explain_terms, diag


core = RecommenderCore()

# -----------------------------
# Демо-каталог тем
# -----------------------------

DEFAULT_THEMES = [
    ThemeCatalogItem(theme_id="t001", title="Контент-план", description="Методика побудови плану, рубрики, календар."),
    ThemeCatalogItem(theme_id="t002", title="Гачки для відео",
                     description="Hook-підходи для перших 3 секунд для Reels/TikTok."),
    ThemeCatalogItem(theme_id="t003", title="Аналіз метрик", description="CTR, ER, утримання, як покращувати."),
    ThemeCatalogItem(theme_id="t004", title="Психологія уваги", description="Когнітивні тригери, сторітелінг."),
    ThemeCatalogItem(theme_id="t005", title="Сторітелінг", description="Сюжетні структури, конфлікт, кульмінація."),
    ThemeCatalogItem(theme_id="t006", title="Персональний бренд", description="Позиціонування, тон голосу, цінності."),
    ThemeCatalogItem(theme_id="t007", title="Навчальний контент",
                     description="Мікро-уроки, чек-листи, формати каруселей."),
    ThemeCatalogItem(theme_id="t008", title="A/B тестування", description="Гіпотези, метрики, дизайн тесту."),
    ThemeCatalogItem(theme_id="t009", title="Автоматизація SMM", description="Інструменти, шаблони, оптимізація часу."),
    ThemeCatalogItem(theme_id="t010", title="Тренди", description="Як відстежувати тренди та адаптувати під нішу."),
]

# -----------------------------
# API
# -----------------------------

app = FastAPI(title="Thematic Content Recommender", version="1.0")


@app.get("/health")
def health():
    return {"status": "ok", "time_utc": utc_now().isoformat()}


@app.post("/events")
def ingest_event(e: AudienceEvent):
    if safe_lower(e.event_type) not in EVENT_WEIGHTS:
        raise HTTPException(status_code=400, detail=f"Unsupported event_type")
    if not e.content_text.strip():
        raise HTTPException(status_code=400, detail="content_text is required")
    store.add_event(e)
    return {"status": "accepted", "stored_events": len(store.events)}


@app.post("/recommendations", response_model=RecommendationResponse)
def get_recommendations(req: RecommendationRequest):
    events = store.events_by_author(req.author_id)
    if len(events) < 3:
        raise HTTPException(status_code=400, detail="Потрібно щонайменше 3 події.")

    themes = req.candidate_themes or DEFAULT_THEMES
    ranked, global_terms, diag = core.recommend(
        events=events, themes=themes, top_k=req.top_k,
        half_life_hours=req.recency_half_life_hours, use_clustering=req.use_clustering
    )

    items = [
        RecommendationItem(
            theme_id=themes[idx].theme_id,
            title=themes[idx].title,
            score=score,
            explain_terms=global_terms[:5]
        ) for idx, score in ranked
    ]

    return RecommendationResponse(
        author_id=req.author_id,
        generated_at=utc_now(),
        items=items,
        diagnostics={k: str(v) for k, v in diag.items()}
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)


# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.


def print_hi(name):
    # Use a breakpoint in the code line below to debug your script.
    print(f'Hi, {name}')  # Press Ctrl+F8 to toggle the breakpoint.


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    print_hi('PyCharm')

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
