ANIME ARCHIVE — SHIKIMORI v4

ПРИЧИНА ИСПРАВЛЕНИЯ
Браузерный JavaScript не может отправить требуемый Shikimori User-Agent приложения. Поэтому браузер больше не обращается к API напрямую.

КАК ТЕПЕРЬ РАБОТАЕТ
1) GitHub Actions запускает update_catalog.py на сервере GitHub.
2) Скрипт обращается к Shikimori с User-Agent приложения и загружает до 1000 тайтлов.
3) Скрипт сохраняет каталог в catalog.json в репозитории.
4) GitHub Pages отдаёт catalog.json с того же домена, поэтому браузеру не нужен CORS-доступ к Shikimori.
5) Каталог обновляется ежедневно в 04:17 UTC и может запускаться вручную.

УСТАНОВКА НА ТЕЛЕФОНЕ
Загрузи в корень репозитория и замени существующие файлы:
- index.html
- sw.js
- catalog.json
- manifest.webmanifest
- icon.svg
- update_catalog.py

ВАЖНО: GitHub Actions workflow находится в WORKFLOW_SETUP.txt. Открой этот файл, скопируй всё его содержимое и на GitHub создай новый файл с точным путём:
.github/workflows/update-shikimori.yml
Вставь туда скопированный YAML и нажми Commit changes.

После этого открой вкладку Actions → Refresh Shikimori anime catalog. Дождись успешного завершения (зелёная галочка). Workflow сам создаст/обновит catalog.json. Если commit каталога не проходит, открой Settings → Actions → General → Workflow permissions и выбери Read and write permissions.

ПЕРЕД ПУБЛИКАЦИЕЙ
Оставь GitHub Pages: Settings → Pages → Deploy from a branch → main → /(root).
После первого успешного workflow обнови сайт. При обновлении установленного PWA перезапусти его или очисти данные сайта, если старая версия всё ещё видна.

Статусы и избранное хранятся локально в браузере. Сделай экспорт списка, чтобы сохранить отметки.
