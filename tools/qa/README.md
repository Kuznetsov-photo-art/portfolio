# QA перед выкаткой

Прогон страницы по матрице: 6 ширин (320, 390, 768, 1024, 1440, 1920) × тёмная/светлая тема × RU/EN = 24 комбинации.
Проверяет горизонтальную прокрутку, текст, вылезающий из проверяемых блоков, и ошибки JS. Работает в безголовом Chrome
(swiftshader), поэтому реальные Safari и iPhone не заменяет.

    cd tools/qa
    python3 qa_matrix.py https://stage.andrewkuznetsov.com / home
    python3 qa_matrix.py https://stage.andrewkuznetsov.com /cases/lab4u/ lab4u

Нужны пакеты `websocket-client` и `pillow` (`python3 -m pip install --user websocket-client pillow`) и Google Chrome.
Проверяемые блоки страницы задаются в `BLOCKS` в qa_matrix.py: при новых правках добавлять туда изменённые блоки.
