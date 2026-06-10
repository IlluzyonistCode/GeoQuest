# GeoQuest — Геолокационная историческая игра

## Быстрый старт (Docker)

```bash
docker-compose up --build
```

После запуска:
- Фронтенд: http://localhost:3000
- API:       http://localhost:5000/api

## Запуск без Docker

### Бэкенд
```bash
cd backend
pip install -r requirements.txt
# Создайте БД PostgreSQL с PostGIS и задайте переменные окружения:
export DATABASE_URL=postgresql://user:pass@localhost:5432/geoquest
export JWT_SECRET_KEY=your-secret-key
python init_db.py   # инициализация БД + тестовые данные
python app.py
```

### Фронтенд
```bash
cd frontend
npm install
REACT_APP_API_URL=http://localhost:5000/api npm start
```

## Тестирование геолокации в браузере
В Chrome DevTools → Sensors → Location: установите координаты
одной из тестовых локаций (например, 51.5330, 46.0340 — Радищевский музей).

## Структура проекта
```
backend/
  app.py          — фабрика Flask-приложения
  models.py       — модели SQLAlchemy + PostGIS
  routes/
    auth.py       — регистрация / вход (JWT)
    locations.py  — поиск локаций (ST_DWithin)
    game.py       — посещение, артефакты, квесты
    profile.py    — профиль, коллекции, достижения
  init_db.py      — инициализация БД, seed-данные (5 саратовских локаций)

frontend/src/
  pages/
    MapPage.js        — главный экран с картой Leaflet
    ProfilePage.js    — профиль и коллекции
    LoginPage.js      — вход
    RegisterPage.js   — регистрация
  components/
    LocationPanel.js  — панель взаимодействия (персонаж / артефакт / квест)
    NavBar.js         — нижняя навигация
    Notification.js   — уведомление о входе в зону
  hooks/
    useGeolocation.js — GPS через browser API
    useAuth.js        — контекст аутентификации
  utils/
    api.js            — axios + JWT-перехватчик
```
