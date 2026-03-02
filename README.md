# AgroResearch - AI-аналитика аграрного сектора

## Описание
Веб-приложение для поиска информации о производстве аграрной продукции по странам и регионам, ценах в долларах США, конкурентоспособности аграрного сектора.

## Технологии
- **Backend**: FastAPI + Python
- **Frontend**: React + Tailwind CSS
- **База данных**: MongoDB
- **AI**: GPT-5.2 (OpenAI)

## Источники данных
- FAO (Food and Agriculture Organization)
- World Bank
- IMF (International Monetary Fund)
- OECD
- Росстат РФ

## Деплой на Render.com

### Backend (Web Service)
1. Создайте Web Service из папки `/backend`
2. Build Command: `pip install -r requirements.txt`
3. Start Command: `uvicorn server:app --host 0.0.0.0 --port $PORT`

### Frontend (Static Site)
1. Создайте Static Site из папки `/frontend`
2. Build Command: `yarn install && yarn build`
3. Publish Directory: `build`

### Переменные окружения Backend
```
MONGO_URL=mongodb+srv://user:pass@cluster.mongodb.net
DB_NAME=agroresearch
EMERGENT_LLM_KEY=your-key
CORS_ORIGINS=*
```

### Переменные окружения Frontend
```
REACT_APP_BACKEND_URL=https://your-backend.onrender.com
```

## Локальный запуск

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --reload --port 8001
```

### Frontend
```bash
cd frontend
yarn install
yarn start
```

## Разработано
Федеральный научный центр аграрной экономики и социального развития сельских территорий
