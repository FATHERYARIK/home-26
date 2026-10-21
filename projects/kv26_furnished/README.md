# Кв. 26 — отдельная меблированная планировка

Рабочий файл: `kv26_furnished.pln`. Создан через Save As из меблированного
варианта 21 октября 2026. Сейчас открыт в Archicad.

Чистая перепланировка сохранена в `../kv26_replanning/kv26_replanning.pln`;
её SHA-256 зафиксирован в `../kv26_replanning/BASELINE.json`.
Исходник БТИ остаётся в `../kv26_bendery/kv26.pln`. Оба файла не менять.

Контуры комнат и площади совпадают с чистой перепланировкой.
Кухонное окно в этой версии уточнено по владельцу: отступ 550 мм от правой
стены, столешница 600 мм перекрывает проекцию окна на 50 мм (пока оценка). Мебель —
на отдельных слоях, данные в `furniture.py` и `furniture.json`.
Подробности расстановки: [FURNITURE.md](FURNITURE.md).

Стол 450 × 1200 мм стоит вдоль кухни, вне зоны обзора ТВ.
Диван 1800 × 2300 мм не выходит вправо за границу воздуховода.

```sh
.venv/bin/python projects/kv26_furnished/verify.py
.venv/bin/python projects/kv26_furnished/furniture.py --apply --check-live
.venv/bin/python projects/kv26_furnished/audit_live.py
.venv/bin/python projects/kv26_furnished/views.py
```

После полной пересборки `build.py` повторно применять `furniture.py --apply`.
Сайт: `?project=furnished`, для чистой перепланировки — `?project=replanning`.
