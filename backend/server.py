from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# LLM Key
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

# Create the main app
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Data sources info
DATA_SOURCES = [
    {
        "id": "fao",
        "name": "FAO",
        "full_name": "Food and Agriculture Organization",
        "url": "https://www.fao.org",
        "description": "Продовольственная и сельскохозяйственная организация ООН"
    },
    {
        "id": "worldbank",
        "name": "World Bank",
        "full_name": "The World Bank",
        "url": "https://data.worldbank.org",
        "description": "Всемирный банк - данные о развитии"
    },
    {
        "id": "imf",
        "name": "IMF",
        "full_name": "International Monetary Fund",
        "url": "https://www.imf.org",
        "description": "Международный валютный фонд"
    },
    {
        "id": "oecd",
        "name": "OECD",
        "full_name": "Organisation for Economic Co-operation and Development",
        "url": "https://data.oecd.org",
        "description": "Организация экономического сотрудничества и развития"
    },
    {
        "id": "rosstat",
        "name": "Росстат",
        "full_name": "Федеральная служба государственной статистики РФ",
        "url": "https://rosstat.gov.ru",
        "description": "Официальная статистика Российской Федерации"
    }
]

# Countries and regions - полный список стран мира
COUNTRIES_REGIONS = [
    # ЕАЭС
    {"id": "russia", "name": "Россия", "region": "ЕАЭС", "code": "RUS"},
    {"id": "kazakhstan", "name": "Казахстан", "region": "ЕАЭС", "code": "KAZ"},
    {"id": "belarus", "name": "Беларусь", "region": "ЕАЭС", "code": "BLR"},
    {"id": "armenia", "name": "Армения", "region": "ЕАЭС", "code": "ARM"},
    {"id": "kyrgyzstan", "name": "Кыргызстан", "region": "ЕАЭС", "code": "KGZ"},
    # ЕС
    {"id": "germany", "name": "Германия", "region": "ЕС", "code": "DEU"},
    {"id": "france", "name": "Франция", "region": "ЕС", "code": "FRA"},
    {"id": "poland", "name": "Польша", "region": "ЕС", "code": "POL"},
    {"id": "spain", "name": "Испания", "region": "ЕС", "code": "ESP"},
    {"id": "italy", "name": "Италия", "region": "ЕС", "code": "ITA"},
    {"id": "netherlands", "name": "Нидерланды", "region": "ЕС", "code": "NLD"},
    {"id": "belgium", "name": "Бельгия", "region": "ЕС", "code": "BEL"},
    {"id": "austria", "name": "Австрия", "region": "ЕС", "code": "AUT"},
    {"id": "sweden", "name": "Швеция", "region": "ЕС", "code": "SWE"},
    {"id": "denmark", "name": "Дания", "region": "ЕС", "code": "DNK"},
    {"id": "finland", "name": "Финляндия", "region": "ЕС", "code": "FIN"},
    {"id": "ireland", "name": "Ирландия", "region": "ЕС", "code": "IRL"},
    {"id": "portugal", "name": "Португалия", "region": "ЕС", "code": "PRT"},
    {"id": "greece", "name": "Греция", "region": "ЕС", "code": "GRC"},
    {"id": "czechia", "name": "Чехия", "region": "ЕС", "code": "CZE"},
    {"id": "hungary", "name": "Венгрия", "region": "ЕС", "code": "HUN"},
    {"id": "romania", "name": "Румыния", "region": "ЕС", "code": "ROU"},
    {"id": "bulgaria", "name": "Болгария", "region": "ЕС", "code": "BGR"},
    {"id": "slovakia", "name": "Словакия", "region": "ЕС", "code": "SVK"},
    {"id": "croatia", "name": "Хорватия", "region": "ЕС", "code": "HRV"},
    {"id": "slovenia", "name": "Словения", "region": "ЕС", "code": "SVN"},
    {"id": "lithuania", "name": "Литва", "region": "ЕС", "code": "LTU"},
    {"id": "latvia", "name": "Латвия", "region": "ЕС", "code": "LVA"},
    {"id": "estonia", "name": "Эстония", "region": "ЕС", "code": "EST"},
    {"id": "cyprus", "name": "Кипр", "region": "ЕС", "code": "CYP"},
    {"id": "luxembourg", "name": "Люксембург", "region": "ЕС", "code": "LUX"},
    {"id": "malta", "name": "Мальта", "region": "ЕС", "code": "MLT"},
    # Северная Америка
    {"id": "usa", "name": "США", "region": "Северная Америка", "code": "USA"},
    {"id": "canada", "name": "Канада", "region": "Северная Америка", "code": "CAN"},
    {"id": "mexico", "name": "Мексика", "region": "Северная Америка", "code": "MEX"},
    # Южная Америка
    {"id": "brazil", "name": "Бразилия", "region": "Южная Америка", "code": "BRA"},
    {"id": "argentina", "name": "Аргентина", "region": "Южная Америка", "code": "ARG"},
    {"id": "chile", "name": "Чили", "region": "Южная Америка", "code": "CHL"},
    {"id": "colombia", "name": "Колумбия", "region": "Южная Америка", "code": "COL"},
    {"id": "peru", "name": "Перу", "region": "Южная Америка", "code": "PER"},
    {"id": "venezuela", "name": "Венесуэла", "region": "Южная Америка", "code": "VEN"},
    {"id": "ecuador", "name": "Эквадор", "region": "Южная Америка", "code": "ECU"},
    {"id": "bolivia", "name": "Боливия", "region": "Южная Америка", "code": "BOL"},
    {"id": "paraguay", "name": "Парагвай", "region": "Южная Америка", "code": "PRY"},
    {"id": "uruguay", "name": "Уругвай", "region": "Южная Америка", "code": "URY"},
    # Азия
    {"id": "china", "name": "Китай", "region": "Азия", "code": "CHN"},
    {"id": "india", "name": "Индия", "region": "Азия", "code": "IND"},
    {"id": "japan", "name": "Япония", "region": "Азия", "code": "JPN"},
    {"id": "south_korea", "name": "Южная Корея", "region": "Азия", "code": "KOR"},
    {"id": "indonesia", "name": "Индонезия", "region": "Азия", "code": "IDN"},
    {"id": "thailand", "name": "Таиланд", "region": "Азия", "code": "THA"},
    {"id": "vietnam", "name": "Вьетнам", "region": "Азия", "code": "VNM"},
    {"id": "philippines", "name": "Филиппины", "region": "Азия", "code": "PHL"},
    {"id": "malaysia", "name": "Малайзия", "region": "Азия", "code": "MYS"},
    {"id": "singapore", "name": "Сингапур", "region": "Азия", "code": "SGP"},
    {"id": "pakistan", "name": "Пакистан", "region": "Азия", "code": "PAK"},
    {"id": "bangladesh", "name": "Бангладеш", "region": "Азия", "code": "BGD"},
    {"id": "myanmar", "name": "Мьянма", "region": "Азия", "code": "MMR"},
    {"id": "sri_lanka", "name": "Шри-Ланка", "region": "Азия", "code": "LKA"},
    {"id": "nepal", "name": "Непал", "region": "Азия", "code": "NPL"},
    {"id": "cambodia", "name": "Камбоджа", "region": "Азия", "code": "KHM"},
    {"id": "mongolia", "name": "Монголия", "region": "Азия", "code": "MNG"},
    {"id": "north_korea", "name": "КНДР", "region": "Азия", "code": "PRK"},
    {"id": "taiwan", "name": "Тайвань", "region": "Азия", "code": "TWN"},
    # Ближний Восток
    {"id": "turkey", "name": "Турция", "region": "Ближний Восток", "code": "TUR"},
    {"id": "iran", "name": "Иран", "region": "Ближний Восток", "code": "IRN"},
    {"id": "iraq", "name": "Ирак", "region": "Ближний Восток", "code": "IRQ"},
    {"id": "saudi_arabia", "name": "Саудовская Аравия", "region": "Ближний Восток", "code": "SAU"},
    {"id": "uae", "name": "ОАЭ", "region": "Ближний Восток", "code": "ARE"},
    {"id": "israel", "name": "Израиль", "region": "Ближний Восток", "code": "ISR"},
    {"id": "jordan", "name": "Иордания", "region": "Ближний Восток", "code": "JOR"},
    {"id": "lebanon", "name": "Ливан", "region": "Ближний Восток", "code": "LBN"},
    {"id": "syria", "name": "Сирия", "region": "Ближний Восток", "code": "SYR"},
    {"id": "yemen", "name": "Йемен", "region": "Ближний Восток", "code": "YEM"},
    {"id": "oman", "name": "Оман", "region": "Ближний Восток", "code": "OMN"},
    {"id": "kuwait", "name": "Кувейт", "region": "Ближний Восток", "code": "KWT"},
    {"id": "qatar", "name": "Катар", "region": "Ближний Восток", "code": "QAT"},
    {"id": "bahrain", "name": "Бахрейн", "region": "Ближний Восток", "code": "BHR"},
    # Центральная Азия
    {"id": "uzbekistan", "name": "Узбекистан", "region": "Центральная Азия", "code": "UZB"},
    {"id": "turkmenistan", "name": "Туркменистан", "region": "Центральная Азия", "code": "TKM"},
    {"id": "tajikistan", "name": "Таджикистан", "region": "Центральная Азия", "code": "TJK"},
    {"id": "afghanistan", "name": "Афганистан", "region": "Центральная Азия", "code": "AFG"},
    {"id": "azerbaijan", "name": "Азербайджан", "region": "Центральная Азия", "code": "AZE"},
    {"id": "georgia", "name": "Грузия", "region": "Центральная Азия", "code": "GEO"},
    # Африка
    {"id": "egypt", "name": "Египет", "region": "Африка", "code": "EGY"},
    {"id": "south_africa", "name": "ЮАР", "region": "Африка", "code": "ZAF"},
    {"id": "nigeria", "name": "Нигерия", "region": "Африка", "code": "NGA"},
    {"id": "kenya", "name": "Кения", "region": "Африка", "code": "KEN"},
    {"id": "ethiopia", "name": "Эфиопия", "region": "Африка", "code": "ETH"},
    {"id": "morocco", "name": "Марокко", "region": "Африка", "code": "MAR"},
    {"id": "algeria", "name": "Алжир", "region": "Африка", "code": "DZA"},
    {"id": "tunisia", "name": "Тунис", "region": "Африка", "code": "TUN"},
    {"id": "libya", "name": "Ливия", "region": "Африка", "code": "LBY"},
    {"id": "sudan", "name": "Судан", "region": "Африка", "code": "SDN"},
    {"id": "tanzania", "name": "Танзания", "region": "Африка", "code": "TZA"},
    {"id": "ghana", "name": "Гана", "region": "Африка", "code": "GHA"},
    {"id": "cote_divoire", "name": "Кот-д'Ивуар", "region": "Африка", "code": "CIV"},
    {"id": "cameroon", "name": "Камерун", "region": "Африка", "code": "CMR"},
    {"id": "uganda", "name": "Уганда", "region": "Африка", "code": "UGA"},
    {"id": "senegal", "name": "Сенегал", "region": "Африка", "code": "SEN"},
    {"id": "zimbabwe", "name": "Зимбабве", "region": "Африка", "code": "ZWE"},
    {"id": "zambia", "name": "Замбия", "region": "Африка", "code": "ZMB"},
    {"id": "angola", "name": "Ангола", "region": "Африка", "code": "AGO"},
    {"id": "mozambique", "name": "Мозамбик", "region": "Африка", "code": "MOZ"},
    {"id": "madagascar", "name": "Мадагаскар", "region": "Африка", "code": "MDG"},
    {"id": "mali", "name": "Мали", "region": "Африка", "code": "MLI"},
    {"id": "burkina_faso", "name": "Буркина-Фасо", "region": "Африка", "code": "BFA"},
    {"id": "niger", "name": "Нигер", "region": "Африка", "code": "NER"},
    {"id": "congo_drc", "name": "ДР Конго", "region": "Африка", "code": "COD"},
    # Океания
    {"id": "australia", "name": "Австралия", "region": "Океания", "code": "AUS"},
    {"id": "new_zealand", "name": "Новая Зеландия", "region": "Океания", "code": "NZL"},
    {"id": "papua_new_guinea", "name": "Папуа-Новая Гвинея", "region": "Океания", "code": "PNG"},
    {"id": "fiji", "name": "Фиджи", "region": "Океания", "code": "FJI"},
    # Европа (не ЕС)
    {"id": "uk", "name": "Великобритания", "region": "Европа", "code": "GBR"},
    {"id": "switzerland", "name": "Швейцария", "region": "Европа", "code": "CHE"},
    {"id": "norway", "name": "Норвегия", "region": "Европа", "code": "NOR"},
    {"id": "ukraine", "name": "Украина", "region": "Европа", "code": "UKR"},
    {"id": "serbia", "name": "Сербия", "region": "Европа", "code": "SRB"},
    {"id": "bosnia", "name": "Босния и Герцеговина", "region": "Европа", "code": "BIH"},
    {"id": "albania", "name": "Албания", "region": "Европа", "code": "ALB"},
    {"id": "north_macedonia", "name": "Северная Македония", "region": "Европа", "code": "MKD"},
    {"id": "montenegro", "name": "Черногория", "region": "Европа", "code": "MNE"},
    {"id": "moldova", "name": "Молдова", "region": "Европа", "code": "MDA"},
    {"id": "iceland", "name": "Исландия", "region": "Европа", "code": "ISL"},
    # Центральная Америка и Карибы
    {"id": "guatemala", "name": "Гватемала", "region": "Центральная Америка", "code": "GTM"},
    {"id": "cuba", "name": "Куба", "region": "Центральная Америка", "code": "CUB"},
    {"id": "dominican_republic", "name": "Доминиканская Республика", "region": "Центральная Америка", "code": "DOM"},
    {"id": "haiti", "name": "Гаити", "region": "Центральная Америка", "code": "HTI"},
    {"id": "honduras", "name": "Гондурас", "region": "Центральная Америка", "code": "HND"},
    {"id": "nicaragua", "name": "Никарагуа", "region": "Центральная Америка", "code": "NIC"},
    {"id": "costa_rica", "name": "Коста-Рика", "region": "Центральная Америка", "code": "CRI"},
    {"id": "panama", "name": "Панама", "region": "Центральная Америка", "code": "PAN"},
    {"id": "jamaica", "name": "Ямайка", "region": "Центральная Америка", "code": "JAM"},
]

# Agricultural products
AGRI_PRODUCTS = [
    {"id": "wheat", "name": "Пшеница", "category": "Зерновые"},
    {"id": "corn", "name": "Кукуруза", "category": "Зерновые"},
    {"id": "rice", "name": "Рис", "category": "Зерновые"},
    {"id": "barley", "name": "Ячмень", "category": "Зерновые"},
    {"id": "soybeans", "name": "Соя", "category": "Масличные"},
    {"id": "sunflower", "name": "Подсолнечник", "category": "Масличные"},
    {"id": "sugar", "name": "Сахар", "category": "Прочее"},
    {"id": "cotton", "name": "Хлопок", "category": "Технические"},
    {"id": "beef", "name": "Говядина", "category": "Мясо"},
    {"id": "pork", "name": "Свинина", "category": "Мясо"},
    {"id": "poultry", "name": "Птица", "category": "Мясо"},
    {"id": "milk", "name": "Молоко", "category": "Молочные"},
    {"id": "vegetables", "name": "Овощи", "category": "Овощи и фрукты"},
    {"id": "fruits", "name": "Фрукты", "category": "Овощи и фрукты"}
]

# Models
class SearchQuery(BaseModel):
    query: str
    sources: Optional[List[str]] = None
    countries: Optional[List[str]] = None
    products: Optional[List[str]] = None

class SearchResult(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    query: str
    response: str
    sources_used: List[str]
    countries_mentioned: List[str]
    products_mentioned: List[str]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SearchHistoryItem(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str
    query: str
    response_preview: str
    timestamp: str
    sources_used: List[str]

# AI Search function
async def perform_ai_search(query: str, sources: List[str], countries: List[str], products: List[str]) -> str:
    """Perform AI-powered search for agricultural data"""
    
    source_names = [s['full_name'] for s in DATA_SOURCES if s['id'] in sources] if sources else [s['full_name'] for s in DATA_SOURCES]
    country_names = [c['name'] for c in COUNTRIES_REGIONS if c['id'] in countries] if countries else []
    product_names = [p['name'] for p in AGRI_PRODUCTS if p['id'] in products] if products else []
    
    system_message = """Вы - эксперт-аналитик в области сельского хозяйства и аграрной экономики. 
Ваша задача - предоставлять точную и актуальную информацию о:
- Производстве аграрной продукции по странам и регионам
- Ценах на сельскохозяйственную продукцию в долларах США
- Конкурентоспособности аграрного сектора экономики
- Экспорте и импорте сельскохозяйственной продукции
- Статистике и трендах в аграрном секторе

Используйте данные из следующих международных организаций:
- FAO (Продовольственная и сельскохозяйственная организация ООН)
- World Bank (Всемирный банк)
- IMF (Международный валютный фонд)
- OECD (Организация экономического сотрудничества и развития)

Отвечайте на русском языке. Предоставляйте конкретные цифры, статистику и сравнения где это возможно.
Структурируйте ответ с использованием заголовков и списков для лучшей читаемости.
В конце ответа укажите источники данных."""

    context_parts = []
    if source_names:
        context_parts.append(f"Источники данных: {', '.join(source_names)}")
    if country_names:
        context_parts.append(f"Страны для анализа: {', '.join(country_names)}")
    if product_names:
        context_parts.append(f"Продукты для анализа: {', '.join(product_names)}")
    
    full_query = query
    if context_parts:
        full_query = f"{query}\n\nКонтекст запроса:\n" + "\n".join(context_parts)
    
    chat = LlmChat(
        api_key=EMERGENT_LLM_KEY,
        session_id=str(uuid.uuid4()),
        system_message=system_message
    ).with_model("openai", "gpt-5.2")
    
    user_message = UserMessage(text=full_query)
    response = await chat.send_message(user_message)
    
    return response

# Routes
@api_router.get("/")
async def root():
    return {"message": "AgroResearch API - Поиск аграрных данных"}

@api_router.get("/sources")
async def get_sources():
    """Get list of available data sources"""
    return {"sources": DATA_SOURCES}

@api_router.get("/countries")
async def get_countries():
    """Get list of countries and regions"""
    # Group by region
    regions = {}
    for country in COUNTRIES_REGIONS:
        region = country['region']
        if region not in regions:
            regions[region] = []
        regions[region].append(country)
    return {"countries": COUNTRIES_REGIONS, "regions": regions}

@api_router.get("/products")
async def get_products():
    """Get list of agricultural products"""
    # Group by category
    categories = {}
    for product in AGRI_PRODUCTS:
        category = product['category']
        if category not in categories:
            categories[category] = []
        categories[category].append(product)
    return {"products": AGRI_PRODUCTS, "categories": categories}

@api_router.post("/search", response_model=SearchResult)
async def search(search_query: SearchQuery):
    """Perform AI-powered search for agricultural data"""
    try:
        sources = search_query.sources or [s['id'] for s in DATA_SOURCES]
        countries = search_query.countries or []
        products = search_query.products or []
        
        response = await perform_ai_search(
            search_query.query,
            sources,
            countries,
            products
        )
        
        result = SearchResult(
            query=search_query.query,
            response=response,
            sources_used=sources,
            countries_mentioned=countries,
            products_mentioned=products
        )
        
        # Save to history
        doc = result.model_dump()
        doc['timestamp'] = doc['timestamp'].isoformat()
        await db.search_history.insert_one(doc)
        
        return result
    except Exception as e:
        logging.error(f"Search error: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка поиска: {str(e)}")

@api_router.get("/search/history")
async def get_search_history(limit: int = 20):
    """Get search history"""
    history = await db.search_history.find(
        {}, 
        {"_id": 0}
    ).sort("timestamp", -1).limit(limit).to_list(limit)
    
    items = []
    for h in history:
        items.append(SearchHistoryItem(
            id=h['id'],
            query=h['query'],
            response_preview=h['response'][:200] + "..." if len(h['response']) > 200 else h['response'],
            timestamp=h['timestamp'],
            sources_used=h['sources_used']
        ))
    
    return {"history": items}

@api_router.get("/search/history/{search_id}")
async def get_search_result(search_id: str):
    """Get specific search result"""
    result = await db.search_history.find_one({"id": search_id}, {"_id": 0})
    if not result:
        raise HTTPException(status_code=404, detail="Результат не найден")
    return result

@api_router.delete("/search/history/{search_id}")
async def delete_search_history(search_id: str):
    """Delete search from history"""
    result = await db.search_history.delete_one({"id": search_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return {"message": "Запись удалена"}

@api_router.delete("/search/history")
async def clear_search_history():
    """Clear all search history"""
    await db.search_history.delete_many({})
    return {"message": "История очищена"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
