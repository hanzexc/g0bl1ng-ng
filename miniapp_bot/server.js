const express = require('express');
const path = require('path');
const TelegramBot = require('node-telegram-bot-api');

// Токен бота от BotFather
const TOKEN = '8421768039:AAF9ZjFrpTJbseIjzOCu481RTPe4fh7ATXU';

// --- Бот (long polling) ---
const bot = new TelegramBot(TOKEN, { polling: true });

// --- Express-сервер для mini app ---
const app = express();
const PORT = process.env.PORT || 3000;

// раздаём статические файлы из папки webapp
app.use(express.static(path.join(__dirname, 'webapp')));

app.get('/ping', (req, res) => {
  res.send('pong');
});

app.listen(PORT, () => {
  console.log(`Server is running on http://localhost:${PORT}`);
});

// /start с кнопкой WebApp
bot.onText(/\/start/, (msg) => {
  const chatId = msg.chat.id;

  // сюда подставь https-адрес, который даёт cloudflared
    const webAppUrl = 'https://bay-athens-readily-fellow.trycloudflare.com';


  bot.sendMessage(chatId, 'Открой mini app:', {
    reply_markup: {
      keyboard: [[{
        text: 'Открыть mini app',
        web_app: { url: webAppUrl }
      }]],
      resize_keyboard: true,
      one_time_keyboard: false
    }
  });
});

// данные, приходящие из mini app
bot.on('web_app_data', (msg) => {
  const chatId = msg.chat.id;

  try {
    const data = JSON.parse(msg.web_app_data.data);
    console.log('Received data from WebApp:', data);

    if (data.action === 'select_group') {
      // пользователь выбрал группу
      bot.sendMessage(
        chatId,
        `Группа выбрана:\n\nНазвание: ${data.groupTitle}\nID: ${data.groupId}`
      );

      // тут позже можно дернуть ваш backend:
      // await axios.post('https://your-backend/api/set-group', {
      //   telegramId: chatId,
      //   groupId: data.groupId,
      // });

    } else {
      // на всякий случай — другие типы действий
      bot.sendMessage(
        chatId,
        `Получил данные из mini app:\n${JSON.stringify(data, null, 2)}`
      );
    }
  } catch (e) {
    console.error('Error parsing web app data:', e);
    bot.sendMessage(chatId, 'Ошибка при обработке данных из mini app');
  }
});
