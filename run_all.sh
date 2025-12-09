#!/bin/zsh

# всегда начинаем в папке скрипта
cd "$(dirname "$0")"

echo "Запускаю Python-бота (notifier)..."
source venv-py312/bin/activate
cd notifier_bot
python main.py &
PY_BOT_PID=$!

echo "Python-бот запущен с PID $PY_BOT_PID"

# возвращаемся в корень и запускаем Node-бота
cd ..
cd miniapp_bot
echo "Запускаю Node-бота (mini app)..."
npm start

# если ты остановил Node (Ctrl+C), останавливаем и Python-бота
echo "Останавливаю Python-бота..."
kill $PY_BOT_PID 2>/dev/null || true
echo "Готово."
