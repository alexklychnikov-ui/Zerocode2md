# lesson2md: Zerocoder URL → Markdown

Конвертирует урок GetCourse в файл `output/Zerocoder - {заголовок}.md`.

## Вход

Пользователь передаёт ссылку на урок **после команды**, например:

```
/lesson2md https://university.zerocoder.ru/pl/teach/control/lesson/view?id=343667586
```

Если ссылки нет — попроси её.

## Действия

1. Возьми URL урока из сообщения пользователя.
2. Убедись, что в `.env` заданы `ZEROCODER_USER` и `ZEROCODER_PASSWORD`.
3. Выполни из корня репозитория (`c:\Python\Projects\Zerocode2md`):

```powershell
.\venv\Scripts\python.exe -m src.main "<lesson_url>"
```

4. При успехе — покажи путь к сохранённому `.md` и кратко подтверди (заголовок, размер).
5. При ошибке — разбери причину (auth, URL, сеть). **Не выводи пароль и содержимое `.env`.**

## Ограничения

- Только уроки с `university.zerocoder.ru` (или `ZEROCODER_BASE_URL` из `.env`).
- Поддерживаются форматы `.../lesson/view?id=...` и `.../lesson/view/id/...`.
- Выходная папка: `output/` (или `ZEROCODER_OUTPUT_DIR`).
