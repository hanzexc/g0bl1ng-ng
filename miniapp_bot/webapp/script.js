const tg = window.Telegram.WebApp;

tg.expand();

const statusEl = document.getElementById('status');
const groupsListEl = document.getElementById('groupsList');
const addGroupCard = document.getElementById('addGroupCard');

let selectedGroupId = null;

// !!! ВАЖНО: сюда впиши username ПИТОН-БОТА, которого надо добавлять в группы
// без @, только имя, например 'goida_notifier_bot'
const NOTIFIER_BOT_USERNAME = 'YOUR_NOTIFIER_BOT_USERNAME';

// ---- Плашка "Добавить группу" ----

if (addGroupCard) {
  addGroupCard.addEventListener('click', () => {
    const link = `https://t.me/${NOTIFIER_BOT_USERNAME}?startgroup=add_group`;
    // Открываем телеграм-ссылку через WebApp API
    tg.openTelegramLink(link);
  });
}

/**
 * Список групп.
 * ВАЖНО: в поле chatId нужно подставить
 * реальные ID телеграм-чатов (отрицательные числа вида -1001234567890).
 */
const GROUPS = [
  {
    id: 'iu9-11b',
    emoji: '🧠',
    title: 'ИУ9-11Б',
    subtitle: 'Бакалавриат, 1 курс',
    chatId: -1001111111111 // TODO: заменить на реальный ID
  },
  {
    id: 'iu9-21b',
    emoji: '💻',
    title: 'ИУ9-21Б',
    subtitle: 'Бакалавриат, 2 курс',
    chatId: -1002222222222 // TODO
  },
  {
    id: 'iu9-31b',
    emoji: '📘',
    title: 'ИУ9-31Б',
    subtitle: 'Бакалавриат, 3 курс',
    chatId: -1003333333333 // TODO
  },
  {
    id: 'iu9-41b',
    emoji: '🎓',
    title: 'ИУ9-41Б',
    subtitle: 'Выпускной курс',
    chatId: -1004444444444 // TODO
  }
];

// рендерим карточки групп
function renderGroups() {
  groupsListEl.innerHTML = '';

  GROUPS.forEach((group) => {
    const card = document.createElement('div');
    card.className = 'group-card';
    card.dataset.groupId = group.id;

    card.innerHTML = `
      <div class="group-card__emoji">${group.emoji}</div>
      <div class="group-card__main">
        <div class="group-card__title">${group.title}</div>
        <div class="group-card__subtitle">${group.subtitle}</div>
      </div>
      <div class="group-card__tag">группа</div>
    `;

    card.addEventListener('click', () => onGroupClick(group, card));
    groupsListEl.appendChild(card);
  });
}

function onGroupClick(group, cardElement) {
  selectedGroupId = group.id;

  // визуально подсветить выбранную карточку
  document.querySelectorAll('.group-card').forEach((el) => {
    el.classList.toggle('group-card--selected', el === cardElement);
  });

  statusEl.innerText = `Группа «${group.title}» выбрана. Отправляем в бота...`;

  const payload = {
    action: 'select_group',
    groupId: group.id,
    groupTitle: group.title,
    chatId: group.chatId
  };

  try {
    tg.sendData(JSON.stringify(payload));
    statusEl.innerText = `Группа «${group.title}» выбрана ✅`;
    setTimeout(() => tg.close(), 600);
  } catch (e) {
    console.error(e);
    statusEl.innerText = 'Не удалось отправить данные боту 😢';
  }
}

renderGroups();
