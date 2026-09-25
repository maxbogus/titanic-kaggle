# PROFILE_PLAN — 90-дневный план прокачки Kaggle-профиля

> Это рабочий roadmap. Обновляйте по мере выполнения. Каждое действие =
> конкретный `make` target из Makefile.

## Phase 1 — Seed (неделя 1–2): фундамент

- [ ] **Профиль заполнен**: фото + bio + tagline + pin -> **Stylish**, **Bookmarker** (своё)
- [ ] Пройти **3 Learn Courses** (Intro to ML, Pandas, Data Cleaning) -> **Learner**
- [ ] Запустить `make streak-login` в cron каждый день -> **7 Day Login Streak**
- [x] ✅ **Titanic v1** (ensemble LR+RF+GB) → public LB **0.77033** (2026-09-24) — ACTIVE
- [x] ⚠ **Titanic v2** (threshold+ticket+multi-seed) → public LB **0.76794** (2026-09-25, regression — see F-004)
- [x] ✅ **Competitor** + **Getting Started Competitor** бейджи
- [ ] Опубликовать 1 EDA-ноутбук (на базе `~/Repositories/evehicle_pred/data/train.csv` или Titanic) -> **Python Coder**, **Code Tagger**
- [ ] Опубликовать 2 датасета (EV Adoption + Insurance) с полным README -> **Dataset Creator**, **Dataset Documenter (10/10)**, **Dataset Tagger**, **API Dataset Creator**
- [ ] 1 сабмит в `playground-series-s6e9` -> **Playground Competitor**

## Phase 2 — Content (неделя 3–6): контент-машина

- [ ] 5 публичных ноутбуков: 2 EDA, 1 baseline tutorial, 1 advanced model, 1 utility script
- [ ] 2 production-grade датасета из реальных Kaggle-источников
- [ ] 1 linked-датасет (через GCS/GitHub URL)
- [ ] Пройти ещё 7 Learn Courses -> **Student**
- [ ] **Code Submitter** на одном коде-соревновании
- [ ] По 1 сабмиту во все типы соревнований -> Competitor family

## Phase 3 — Streak & Engagement (неделя 7–10): ежедневная машина

- [ ] Авто-логин через cron (через `make streak-login`) -> **30-Day, 100-Day Streak** со временем
- [ ] Submission Streak (7-дневный) на одном длинном соревновании -> **Submission Streak**
- [ ] Привязать Discord через Settings -> **Agent of Discord**
- [ ] 10K views на одном из ноутбуков
- [ ] Ежедневно 1 осмысленный комментарий (социальная машина)
- [ ] Создать Collection -> **Collector**

## Phase 4 — Polish (неделя 11–13): финальная доводка

- [ ] 5 EDA-ноутбуков с упором на insight-качество (форки, апвоуты)
- [ ] 2 production-grade модели в Kaggle Models -> **Model Creator**, **Model Documenter**, **Model Tagger**
- [ ] Пройти 10 курсов -> **Graduate**
- [ ] Получить хотя бы 1 бронзовую медаль в Featured competition

---

## Ежедневный чеклист (cron-friendly)

```bash
# Утром (через cron @daily):
make streak-login

# Раз в неделю (manual):
make plans-today          # посмотреть приоритеты
make achievements-pull    # снапшот достижений
make achievements-diff    # что нового
```

## Отслеживание прогресса

- Локальные артефакты: `ml/streak/state.json`, `ml/cache/achievements_snapshot.json`
- Человеко-читаемо: `docs/ACHIEVEMENTS.md`
- История решений: `docs/ledger/decisions.jsonl`, `findings.jsonl`
