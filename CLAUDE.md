# Archicad-MCP — рабочая папка проектов в Archicad 29

Здесь — всё для работы Claude Code с Archicad: клиент API, скрипты-сборщики моделей, исходники
и история. Папка не привязана к аккаунту Claude: откройте её в Claude Code под любым аккаунтом,
контекст — в этом файле и в `docs/HISTORY.md`. Парная папка для AutoCAD —
`~/Desktop/AutoCAD-MCP` (там тот же объект в DXF).

## Язык и стандарты
- Общение с пользователем — на русском.
- Единицы в геометрии проектов — миллиметры (константы в `geometry.py`); API Archicad — метры
  и радианы (перевод `M = 0.001` в `build.py`), углы камеры 3D — в градусах.
- Подача, которую любит пользователь (образец `~/Desktop/Чертежи.pdf`): серые стены одним телом,
  светлые полы, двери с дугами, окна с подоконниками, размеры в мм, номера помещений в рамке.

## Как устроено
- Archicad 29 (RUS, Apple Silicon) слушает JSON API на `http://127.0.0.1:19723` (до 19743),
  **только пока открыт проект** (на стартовом окне порт закрыт).
- Аддон **Tapir 1.7.2** (`/Applications/Graphisoft/Archicad 29/Расширения Archicad/Tapir/`)
  даёт команды создания/правки элементов. Версия 1.7.1 не умеет `SaveCurrentWindowAsImage`.
- `tools/ac.py` — минимальный клиент без зависимостей: `AC().api("GetAllElements")`,
  `AC().tapir("CreateWalls", {...})`. `tools/snap.py` — снимки плана/3D для самопроверки.
- `docs/api/tapir_commands.json`, `docs/api/tapir_schemas.json` — полные схемы всех команд
  Tapir (смотреть перед вызовом незнакомой команды).
- MCP-сервер `archicad` (https://github.com/alesdev88/Archicad-MCP, пакет
  `archicad-mcp-server`, бинарь `~/.local/bin/archicad-mcp`) прописан в `.mcp.json` этой папки
  и в `~/.claude.json`. Он даёт инструменты `list_instances`, `create_elements`, QA-правила и т. д.
  Скрипты проектов ходят в API напрямую через `tools/ac.py` — так сборка воспроизводима.
  Обновить: `uv tool upgrade archicad-mcp-server`; Tapir — `archicad-mcp install-tapir --latest --replace`.
- Каждый проект — `projects/<имя>/`: `geometry.py` (размеры и допущения), `build.py` (полная
  пересборка модели в открытом Archicad), `views.py` (превью), `check.py` (проверка геометрии
  без Archicad), `source/` (исходники), `<имя>.pln` (сам проект, хранится в приватном GitHub).

## Проверенные вживую особенности API (AC29 + Tapir 1.7.2)
- Стена с `referenceLineLocation: "Outside"` — тело **слева** от направления beg→end.
  Трапециевидная стена: создать, затем `ModifyWalls geometryType=Trapezoid` +
  `SetDetailsOfElements typeSpecificDetails {begThickness, endThickness}`.
- Стены одного материала сливаются (и внахлёст, и при стыке на линии привязки); у разных
  материалов приоритет может прорисовать перегородку сквозь несущую стену — поэтому в kv26
  все стены одного материала.
- Дверь: `oSide=false` — полотно открывается к линии привязки стены, `true` — к телу стены;
  петли у начала стены, когда `oSide == reflected`.
- Окно/дверь: `ModifyWindows/ModifyDoors {reveal: true, revealDepthOffset}` — отступ плоскости
  рамы от грани со стороны линии привязки.
- Высота зоны: `API.SetPropertyValuesOfElements` встроенного свойства `General_Height`
  (`{"type":"length","status":"normal","value":2.6}`), затем `UpdateZones`.
- `GetAllElements` не возвращает 2D (линии, размеры, hotspot) и элементы скрытых слоёв —
  при очистке добирать `GetElementsByType` и сначала показывать скрытые слои.
- Размеры: `CreateAssociativeDimensions` по hotspot-точкам (`CreateHotspots`) в точных координатах.
- 3D-камера: `Set3DProjectionSettings` берёт положения камеры и цели; окно перерисовывается
  после ответа — перед `SaveCurrentWindowAsImage` нужен `RebuildView` и пауза ~2 с.
- `GetPropertyValuesOfElements` может уронить Archicad — перед чтением свойств `SaveProject`.
- `QuitArchicad` (Tapir) закрывает Archicad; открыть проект: `open -a "/Applications/Graphisoft/Archicad 29/Archicad 29.app" файл.pln`.
- Штампы зон на плане не отображаются (подтвердил пользователь; причина не найдена). Метка
  «Выноска Зоны - В Рамке» работает, но площадь пишет в единицах стиля размеров (мм²). Поэтому
  подписи помещений — тексты (`CreateTexts`, style.usedContour = рамка вокруг номера).
- Вид плана: `SetViewSettings` для «Планы Этажей → этаж» (`dimensionStyle: "Миллиметры"`,
  `drawingScale: 50`) и `ChangeWindow {navigatorItemId}` — так применяются стиль размеров и
  масштаб. Высоты текста и размеров — в мм бумаги, поэтому 1:50 делает их мельче.

## Объект: кв. 26, ул. Московская, 30, г. Бендеры
- Исходник — план БТИ `projects/kv26_bendery/source/bti_plan.webp`.
- Высота потолков — 2,60 м (со слов владельца). Между кухней и столовой — перегородка с проёмом
  по центру. На кухне два короба: верх 1,01×0,29, низ 1,53×0,33, правые грани на одной линии.
- Владелец считает толщины стен (сняты по масштабу БТИ) неточными — ждём фактические значения.
- Владелец уточнил: перегородка кухня/столовая той же толщины, что кухня/прихожая.
  Абсолютную толщину владелец не задавал. Площади и подписанные размеры БТИ обязательны: нельзя
  вводить исключения `model_area` или уменьшать столовую ради толщины стены.
  Выступ/уступ у столовой на БТИ отсутствует: грань толстого простенка непрерывна,
  левые грани столовой и прихожей совпадают. Прежнее решение 390/490 мм отменено.
  Из ширин БТИ следуют около 70 мм кухня/столовая, столько же кухня/прихожая;
  столовая/прихожая — расчётные 50 мм из разницы глубин 20 мм. Не удерживать
  неподтверждённые 170 мм ценой выдуманных уступов. Все площади сверяются до 0,1 м².

## Правила работы
1. Геометрию держать в константах `geometry.py`, а не в магических числах по коду.
2. После каждой сборки — `views.py` и смотреть превью; сверять размеры и площади с БТИ
   (`check.py`, `pytest`).
3. Допущения (то, чего нет в исходнике) — в docstring `geometry.py` и сообщать пользователю.
4. После шага — запись в `docs/HISTORY.md` и git-коммит.

## Команды
```bash
uv sync                                               # окружение
uv run pytest -q                                      # тесты геометрии (без Archicad)
uv run ruff check . && uv run ruff format .           # линт/формат
uv run python projects/kv26_bendery/build.py          # пересобрать модель в открытом Archicad
uv run python projects/kv26_bendery/views.py          # превью плана и 3D
open -a "/Applications/Graphisoft/Archicad 29/Archicad 29.app" projects/kv26_bendery/kv26.pln
```
