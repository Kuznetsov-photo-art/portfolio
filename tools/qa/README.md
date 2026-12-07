# QA перед выкаткой

Порядок целиком описан в навыке `portfolio-qa` (~/.claude/skills/portfolio-qa/SKILL.md): обновить данные во всех местах → выложить стенд → матрица → скрины разницы → отчёт → «катим».

## qa_matrix.py — матрица

6 ширин (320, 390, 768, 1024, 1440, 1920) × тёмная/светлая × RU/EN = 24 комбинации на страницу. Ловит:
горизонтальную прокрутку, текст, вылезающий из проверяемых блоков (`BLOCKS`), ошибки JS, битые картинки,
ответы 4xx/5xx (включая саму страницу), русский текст в английской версии, точку в конце фраз.

    cd tools/qa
    python3 qa_matrix.py https://stage.andrewkuznetsov.com / home
    python3 qa_matrix.py https://stage.andrewkuznetsov.com /cases/lab4u/ lab4u
    python3 qa_matrix.py https://stage.andrewkuznetsov.com /cases/lab4u/ lab4u --quick   # 390 и 1440, тёмная — для работы

## diff_shots.py — скрин разницы «бой → стенд»

    python3 diff_shots.py / "[...document.querySelectorAll('.row')].find(r=>r.textContent.includes('Lab4U'))" row.png

1440 RU, 1440 EN, 390 RU; тёмная тема. Страница, которой нет на бою, помечается «нет на этой площадке».

Нужны Google Chrome и пакеты `websocket-client`, `pillow` (`python3 -m pip install --user websocket-client pillow`).
Это безголовый Chrome: реальные Safari и iPhone он не заменяет.
