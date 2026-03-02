import { useState, useEffect } from "react";
import axios from "axios";
import { toast } from "sonner";
import { 
  Search, 
  History, 
  Loader2, 
  Trash2, 
  ChevronRight,
  Globe,
  Database,
  Wheat,
  TrendingUp,
  X,
  Filter,
  Send
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
  SheetDescription,
  SheetTrigger,
} from "@/components/ui/sheet";
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from "@/components/ui/popover";
import { Checkbox } from "@/components/ui/checkbox";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

const API = `${process.env.REACT_APP_BACKEND_URL}/api`;

// Source colors mapping
const sourceColors = {
  fao: "bg-emerald-100 text-emerald-800 border-emerald-300",
  worldbank: "bg-blue-100 text-blue-800 border-blue-300",
  imf: "bg-orange-100 text-orange-800 border-orange-300",
  oecd: "bg-purple-100 text-purple-800 border-purple-300",
  rosstat: "bg-red-100 text-red-800 border-red-300"
};

// Region colors
const regionColors = {
  "ЕАЭС": "bg-red-100 text-red-800",
  "ЕС": "bg-blue-100 text-blue-800",
  "OECD": "bg-green-100 text-green-800",
  "Другие": "bg-purple-100 text-purple-800"
};

export default function Dashboard() {
  const [query, setQuery] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [currentResult, setCurrentResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [sources, setSources] = useState([]);
  const [countries, setCountries] = useState([]);
  const [regions, setRegions] = useState({});
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState({});
  
  // Filters
  const [selectedSources, setSelectedSources] = useState([]);
  const [selectedCountries, setSelectedCountries] = useState([]);
  const [selectedProducts, setSelectedProducts] = useState([]);
  const [historyOpen, setHistoryOpen] = useState(false);
  const [countrySearch, setCountrySearch] = useState("");

  // Fetch initial data
  useEffect(() => {
    fetchSources();
    fetchCountries();
    fetchProducts();
    fetchHistory();
  }, []);

  const fetchSources = async () => {
    try {
      const response = await axios.get(`${API}/sources`);
      setSources(response.data.sources);
    } catch (error) {
      console.error("Error fetching sources:", error);
    }
  };

  const fetchCountries = async () => {
    try {
      const response = await axios.get(`${API}/countries`);
      setCountries(response.data.countries);
      setRegions(response.data.regions);
    } catch (error) {
      console.error("Error fetching countries:", error);
    }
  };

  const fetchProducts = async () => {
    try {
      const response = await axios.get(`${API}/products`);
      setProducts(response.data.products);
      setCategories(response.data.categories);
    } catch (error) {
      console.error("Error fetching products:", error);
    }
  };

  const fetchHistory = async () => {
    try {
      const response = await axios.get(`${API}/search/history`);
      setHistory(response.data.history);
    } catch (error) {
      console.error("Error fetching history:", error);
    }
  };

  const handleSearch = async (e) => {
    e?.preventDefault();
    if (!query.trim()) {
      toast.error("Введите поисковый запрос");
      return;
    }

    setIsLoading(true);
    try {
      const response = await axios.post(`${API}/search`, {
        query: query.trim(),
        sources: selectedSources.length > 0 ? selectedSources : null,
        countries: selectedCountries.length > 0 ? selectedCountries : null,
        products: selectedProducts.length > 0 ? selectedProducts : null
      });
      
      setCurrentResult(response.data);
      fetchHistory();
      toast.success("Поиск завершен");
    } catch (error) {
      console.error("Search error:", error);
      toast.error("Ошибка поиска: " + (error.response?.data?.detail || "Попробуйте позже"));
    } finally {
      setIsLoading(false);
    }
  };

  const loadHistoryItem = async (id) => {
    try {
      const response = await axios.get(`${API}/search/history/${id}`);
      setCurrentResult(response.data);
      setHistoryOpen(false);
    } catch (error) {
      toast.error("Ошибка загрузки результата");
    }
  };

  const deleteHistoryItem = async (id, e) => {
    e.stopPropagation();
    try {
      await axios.delete(`${API}/search/history/${id}`);
      fetchHistory();
      if (currentResult?.id === id) {
        setCurrentResult(null);
      }
      toast.success("Запись удалена");
    } catch (error) {
      toast.error("Ошибка удаления");
    }
  };

  const clearHistory = async () => {
    try {
      await axios.delete(`${API}/search/history`);
      setHistory([]);
      toast.success("История очищена");
    } catch (error) {
      toast.error("Ошибка очистки истории");
    }
  };

  const toggleSource = (id) => {
    setSelectedSources(prev => 
      prev.includes(id) ? prev.filter(s => s !== id) : [...prev, id]
    );
  };

  const toggleCountry = (id) => {
    setSelectedCountries(prev => 
      prev.includes(id) ? prev.filter(c => c !== id) : [...prev, id]
    );
  };

  const toggleProduct = (id) => {
    setSelectedProducts(prev => 
      prev.includes(id) ? prev.filter(p => p !== id) : [...prev, id]
    );
  };

  const clearFilters = () => {
    setSelectedSources([]);
    setSelectedCountries([]);
    setSelectedProducts([]);
  };

  const formatResponse = (text) => {
    if (!text) return "";
    
    // Convert markdown-like formatting to HTML
    return text
      .replace(/^### (.*$)/gim, '<h3 class="text-lg font-bold text-[#1A4D2E] mt-4 mb-2">$1</h3>')
      .replace(/^## (.*$)/gim, '<h2 class="text-xl font-bold text-[#1A4D2E] mt-6 mb-3 border-b-2 border-[#D4A017] pb-1">$1</h2>')
      .replace(/^# (.*$)/gim, '<h1 class="text-2xl font-bold text-[#1A4D2E] mt-6 mb-4">$1</h1>')
      .replace(/\*\*(.*?)\*\*/g, '<strong class="text-[#1A4D2E] font-semibold">$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/^- (.*$)/gim, '<li class="ml-4 mb-1">$1</li>')
      .replace(/^\d+\. (.*$)/gim, '<li class="ml-4 mb-1 list-decimal">$1</li>')
      .replace(/\n\n/g, '</p><p class="mb-3">')
      .replace(/\n/g, '<br/>');
  };

  const activeFiltersCount = selectedSources.length + selectedCountries.length + selectedProducts.length;

  return (
    <div className="min-h-screen bg-[#F9F9F7]">
      {/* Header */}
      <header className="bg-[#1A4D2E] text-white py-4 px-6 sticky top-0 z-50" data-testid="header">
        <div className="max-w-7xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Wheat className="h-8 w-8 text-[#D4A017]" />
            <div>
              <p className="text-[10px] text-white/70 leading-tight mb-0.5">Федеральный научный центр аграрной экономики<br/>и социального развития сельских территорий</p>
              <h1 className="font-heading text-xl font-bold tracking-tight">
                Agro<span className="text-[#D4A017]">Research</span>
              </h1>
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            {/* Stats */}
            <div className="hidden md:flex items-center gap-6 mr-4">
              <div className="flex items-center gap-2">
                <Database className="h-4 w-4 text-[#D4A017]" />
                <span className="text-sm">{sources.length} источников</span>
              </div>
              <div className="flex items-center gap-2">
                <Globe className="h-4 w-4 text-[#D4A017]" />
                <span className="text-sm">{countries.length} стран</span>
              </div>
            </div>
            
            {/* History button */}
            <Sheet open={historyOpen} onOpenChange={setHistoryOpen}>
              <SheetTrigger asChild>
                <Button 
                  variant="outline" 
                  size="sm" 
                  className="bg-white/10 border-white/20 text-white hover:bg-white/20"
                  data-testid="history-button"
                >
                  <History className="h-4 w-4 mr-2" />
                  История
                  {history.length > 0 && (
                    <Badge className="ml-2 bg-[#D4A017] text-black">{history.length}</Badge>
                  )}
                </Button>
              </SheetTrigger>
              <SheetContent className="w-[400px] sm:w-[540px]">
                <SheetHeader>
                  <SheetTitle className="font-heading flex items-center justify-between">
                    <span>История поиска</span>
                    {history.length > 0 && (
                      <Button 
                        variant="ghost" 
                        size="sm" 
                        onClick={clearHistory}
                        className="text-red-600 hover:text-red-700"
                        data-testid="clear-history-button"
                      >
                        <Trash2 className="h-4 w-4 mr-1" />
                        Очистить
                      </Button>
                    )}
                  </SheetTitle>
                  <SheetDescription>
                    Ваши предыдущие поисковые запросы
                  </SheetDescription>
                </SheetHeader>
                <ScrollArea className="h-[calc(100vh-100px)] mt-4">
                  {history.length === 0 ? (
                    <div className="text-center py-8 text-muted-foreground">
                      <History className="h-12 w-12 mx-auto mb-3 opacity-50" />
                      <p>История пуста</p>
                    </div>
                  ) : (
                    <div className="space-y-2">
                      {history.map((item) => (
                        <div
                          key={item.id}
                          className={`history-item group ${currentResult?.id === item.id ? 'active' : ''}`}
                          onClick={() => loadHistoryItem(item.id)}
                          data-testid={`history-item-${item.id}`}
                        >
                          <div className="flex items-start justify-between">
                            <div className="flex-1 min-w-0">
                              <p className="font-medium text-sm truncate">{item.query}</p>
                              <p className="text-xs text-muted-foreground mt-1 line-clamp-2">
                                {item.response_preview}
                              </p>
                              <div className="flex items-center gap-2 mt-2">
                                <span className="text-xs text-muted-foreground">
                                  {new Date(item.timestamp).toLocaleDateString('ru-RU')}
                                </span>
                                <div className="flex gap-1">
                                  {item.sources_used.slice(0, 2).map(s => (
                                    <span key={s} className={`text-xs px-1.5 py-0.5 rounded ${sourceColors[s] || ''}`}>
                                      {s.toUpperCase()}
                                    </span>
                                  ))}
                                </div>
                              </div>
                            </div>
                            <Button
                              variant="ghost"
                              size="sm"
                              className="opacity-0 group-hover:opacity-100 transition-opacity"
                              onClick={(e) => deleteHistoryItem(item.id, e)}
                              data-testid={`delete-history-${item.id}`}
                            >
                              <Trash2 className="h-4 w-4 text-red-500" />
                            </Button>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </ScrollArea>
              </SheetContent>
            </Sheet>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Hero Section */}
        <div className="mb-8 text-center">
          <h2 className="font-heading text-3xl md:text-4xl font-bold text-[#1A4D2E] mb-3">
            Поиск аграрных данных
          </h2>
          <p className="text-muted-foreground max-w-2xl mx-auto">
            AI-ассистент для анализа данных о сельскохозяйственном производстве, ценах и 
            конкурентоспособности аграрного сектора из источников FAO, World Bank, IMF и OECD
          </p>
        </div>

        {/* Search Section */}
        <Card className="mb-8 border-[#1A4D2E]/20" data-testid="search-card">
          <CardContent className="pt-6">
            <form onSubmit={handleSearch} className="space-y-4">
              {/* Search Input */}
              <div className="flex gap-3">
                <div className="relative flex-1">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-muted-foreground" />
                  <Input
                    type="text"
                    placeholder="Например: Производство пшеницы в России за 2023 год..."
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    className="pl-10 h-12 text-base border-[#1A4D2E]/30 focus:border-[#1A4D2E] focus:ring-[#1A4D2E]/20"
                    data-testid="search-input"
                  />
                </div>
                <Button 
                  type="submit" 
                  disabled={isLoading}
                  className="h-12 px-6 bg-[#1A4D2E] hover:bg-[#0D3318] text-white"
                  data-testid="search-button"
                >
                  {isLoading ? (
                    <Loader2 className="h-5 w-5 animate-spin" />
                  ) : (
                    <>
                      <Send className="h-5 w-5 mr-2" />
                      Искать
                    </>
                  )}
                </Button>
              </div>

              {/* Filters */}
              <div className="flex flex-wrap items-center gap-3">
                {/* Sources Filter */}
                <Popover>
                  <PopoverTrigger asChild>
                    <Button 
                      variant="outline" 
                      size="sm"
                      className={selectedSources.length > 0 ? "border-[#1A4D2E] bg-[#1A4D2E]/5" : ""}
                      data-testid="sources-filter-button"
                    >
                      <Database className="h-4 w-4 mr-2" />
                      Источники
                      {selectedSources.length > 0 && (
                        <Badge className="ml-2 bg-[#1A4D2E]">{selectedSources.length}</Badge>
                      )}
                    </Button>
                  </PopoverTrigger>
                  <PopoverContent className="w-80" data-testid="sources-popover">
                    <div className="space-y-3">
                      <h4 className="font-medium text-sm">Выберите источники данных</h4>
                      {sources.map((source) => (
                        <div key={source.id} className="flex items-start space-x-3">
                          <Checkbox
                            id={source.id}
                            checked={selectedSources.includes(source.id)}
                            onCheckedChange={() => toggleSource(source.id)}
                            data-testid={`source-checkbox-${source.id}`}
                          />
                          <div className="grid gap-1 leading-none">
                            <label
                              htmlFor={source.id}
                              className="text-sm font-medium cursor-pointer"
                            >
                              {source.name}
                            </label>
                            <p className="text-xs text-muted-foreground">
                              {source.description}
                            </p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </PopoverContent>
                </Popover>

                {/* Countries Filter */}
                <Popover>
                  <PopoverTrigger asChild>
                    <Button 
                      variant="outline" 
                      size="sm"
                      className={selectedCountries.length > 0 ? "border-[#1A4D2E] bg-[#1A4D2E]/5" : ""}
                      data-testid="countries-filter-button"
                    >
                      <Globe className="h-4 w-4 mr-2" />
                      Страны
                      {selectedCountries.length > 0 && (
                        <Badge className="ml-2 bg-[#1A4D2E]">{selectedCountries.length}</Badge>
                      )}
                    </Button>
                  </PopoverTrigger>
                  <PopoverContent className="w-[500px]" data-testid="countries-popover">
                    <div className="space-y-3">
                      <Input
                        placeholder="Поиск страны..."
                        value={countrySearch}
                        onChange={(e) => setCountrySearch(e.target.value)}
                        className="h-9"
                        data-testid="country-search-input"
                      />
                      <Tabs defaultValue={Object.keys(regions)[0] || "ЕАЭС"} className="w-full">
                        <TabsList className="flex flex-wrap h-auto gap-1">
                          {Object.keys(regions).map((region) => (
                            <TabsTrigger key={region} value={region} className="text-xs px-2 py-1">
                              {region}
                            </TabsTrigger>
                          ))}
                        </TabsList>
                        <ScrollArea className="h-48 mt-3">
                          {Object.entries(regions).map(([region, regionCountries]) => (
                            <TabsContent key={region} value={region} className="space-y-2 mt-0">
                              {regionCountries
                                .filter(c => c.name.toLowerCase().includes(countrySearch.toLowerCase()))
                                .map((country) => (
                                <div key={country.id} className="flex items-center space-x-3">
                                  <Checkbox
                                    id={country.id}
                                    checked={selectedCountries.includes(country.id)}
                                    onCheckedChange={() => toggleCountry(country.id)}
                                    data-testid={`country-checkbox-${country.id}`}
                                  />
                                  <label
                                    htmlFor={country.id}
                                    className="text-sm cursor-pointer flex items-center gap-2"
                                  >
                                    {country.name}
                                    <span className="text-xs text-muted-foreground">({country.code})</span>
                                  </label>
                                </div>
                              ))}
                            </TabsContent>
                          ))}
                        </ScrollArea>
                      </Tabs>
                    </div>
                  </PopoverContent>
                </Popover>

                {/* Products Filter */}
                <Popover>
                  <PopoverTrigger asChild>
                    <Button 
                      variant="outline" 
                      size="sm"
                      className={selectedProducts.length > 0 ? "border-[#1A4D2E] bg-[#1A4D2E]/5" : ""}
                      data-testid="products-filter-button"
                    >
                      <Wheat className="h-4 w-4 mr-2" />
                      Продукты
                      {selectedProducts.length > 0 && (
                        <Badge className="ml-2 bg-[#1A4D2E]">{selectedProducts.length}</Badge>
                      )}
                    </Button>
                  </PopoverTrigger>
                  <PopoverContent className="w-80" data-testid="products-popover">
                    <ScrollArea className="h-64">
                      <div className="space-y-4">
                        {Object.entries(categories).map(([category, categoryProducts]) => (
                          <div key={category}>
                            <h4 className="font-medium text-sm mb-2 text-[#1A4D2E]">{category}</h4>
                            <div className="space-y-2">
                              {categoryProducts.map((product) => (
                                <div key={product.id} className="flex items-center space-x-3">
                                  <Checkbox
                                    id={product.id}
                                    checked={selectedProducts.includes(product.id)}
                                    onCheckedChange={() => toggleProduct(product.id)}
                                    data-testid={`product-checkbox-${product.id}`}
                                  />
                                  <label
                                    htmlFor={product.id}
                                    className="text-sm cursor-pointer"
                                  >
                                    {product.name}
                                  </label>
                                </div>
                              ))}
                            </div>
                          </div>
                        ))}
                      </div>
                    </ScrollArea>
                  </PopoverContent>
                </Popover>

                {/* Clear Filters */}
                {activeFiltersCount > 0 && (
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={clearFilters}
                    className="text-red-600 hover:text-red-700 hover:bg-red-50"
                    data-testid="clear-filters-button"
                  >
                    <X className="h-4 w-4 mr-1" />
                    Сбросить фильтры ({activeFiltersCount})
                  </Button>
                )}
              </div>

              {/* Active Filters Display */}
              {activeFiltersCount > 0 && (
                <div className="flex flex-wrap gap-2 pt-2">
                  {selectedSources.map(id => {
                    const source = sources.find(s => s.id === id);
                    return source && (
                      <Badge 
                        key={id} 
                        variant="secondary"
                        className={`${sourceColors[id]} cursor-pointer`}
                        onClick={() => toggleSource(id)}
                      >
                        {source.name}
                        <X className="h-3 w-3 ml-1" />
                      </Badge>
                    );
                  })}
                  {selectedCountries.map(id => {
                    const country = countries.find(c => c.id === id);
                    return country && (
                      <Badge 
                        key={id} 
                        variant="secondary"
                        className={`${regionColors[country.region]} cursor-pointer`}
                        onClick={() => toggleCountry(id)}
                      >
                        {country.name}
                        <X className="h-3 w-3 ml-1" />
                      </Badge>
                    );
                  })}
                  {selectedProducts.map(id => {
                    const product = products.find(p => p.id === id);
                    return product && (
                      <Badge 
                        key={id} 
                        variant="secondary"
                        className="bg-amber-100 text-amber-800 cursor-pointer"
                        onClick={() => toggleProduct(id)}
                      >
                        {product.name}
                        <X className="h-3 w-3 ml-1" />
                      </Badge>
                    );
                  })}
                </div>
              )}
            </form>
          </CardContent>
        </Card>

        {/* Results Section */}
        {isLoading && (
          <Card className="animate-fade-in" data-testid="loading-card">
            <CardContent className="py-12 text-center">
              <div className="loading-dots mx-auto mb-4">
                <span></span>
                <span></span>
                <span></span>
              </div>
              <p className="text-muted-foreground">Анализирую данные из международных источников...</p>
            </CardContent>
          </Card>
        )}

        {currentResult && !isLoading && (
          <Card className="animate-fade-in response-card" data-testid="result-card">
            <CardHeader className="border-b">
              <div className="flex items-start justify-between">
                <div>
                  <CardTitle className="font-heading text-xl text-[#1A4D2E]">
                    Результат поиска
                  </CardTitle>
                  <p className="text-sm text-muted-foreground mt-1">
                    Запрос: "{currentResult.query}"
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  {currentResult.sources_used?.map(source => (
                    <Badge 
                      key={source} 
                      variant="outline"
                      className={sourceColors[source]}
                    >
                      {source.toUpperCase()}
                    </Badge>
                  ))}
                </div>
              </div>
              
              {/* Metadata */}
              <div className="flex flex-wrap gap-2 mt-3">
                {currentResult.countries_mentioned?.length > 0 && (
                  <div className="flex items-center gap-1">
                    <Globe className="h-4 w-4 text-muted-foreground" />
                    <span className="text-xs text-muted-foreground">
                      Страны: {currentResult.countries_mentioned.map(c => 
                        countries.find(co => co.id === c)?.name
                      ).filter(Boolean).join(", ")}
                    </span>
                  </div>
                )}
                {currentResult.products_mentioned?.length > 0 && (
                  <div className="flex items-center gap-1 ml-3">
                    <Wheat className="h-4 w-4 text-muted-foreground" />
                    <span className="text-xs text-muted-foreground">
                      Продукты: {currentResult.products_mentioned.map(p => 
                        products.find(pr => pr.id === p)?.name
                      ).filter(Boolean).join(", ")}
                    </span>
                  </div>
                )}
              </div>
            </CardHeader>
            <CardContent className="pt-6">
              <div 
                className="prose-agro max-w-none"
                dangerouslySetInnerHTML={{ __html: `<p>${formatResponse(currentResult.response)}</p>` }}
                data-testid="result-content"
              />
            </CardContent>
          </Card>
        )}

        {/* Empty State */}
        {!currentResult && !isLoading && (
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-4" data-testid="sources-grid">
            {sources.map((source) => (
              <Card 
                key={source.id} 
                className="hover:-translate-y-1 hover:shadow-lg transition-all duration-300 cursor-pointer border-transparent hover:border-[#1A4D2E]/30"
                onClick={() => {
                  setSelectedSources([source.id]);
                  setQuery(`Актуальные данные из ${source.full_name}`);
                }}
                data-testid={`source-card-${source.id}`}
              >
                <CardContent className="pt-6">
                  <div className={`w-12 h-12 rounded-lg flex items-center justify-center mb-4 ${sourceColors[source.id]}`}>
                    <Database className="h-6 w-6" />
                  </div>
                  <h3 className="font-heading font-bold text-[#1A4D2E]">{source.name}</h3>
                  <p className="text-sm text-muted-foreground mt-1">{source.description}</p>
                  <div className="flex items-center mt-3 text-[#1A4D2E] text-sm font-medium">
                    Искать <ChevronRight className="h-4 w-4 ml-1" />
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {/* Quick Search Suggestions */}
        {!currentResult && !isLoading && (
          <div className="mt-8">
            <h3 className="font-heading font-bold text-[#1A4D2E] mb-4">Популярные запросы</h3>
            <div className="flex flex-wrap gap-2">
              {[
                "Производство пшеницы в России 2023",
                "Цены на зерно в странах ЕАЭС",
                "Экспорт сои из Бразилии",
                "Конкурентоспособность аграрного сектора ЕС",
                "Мировые цены на молочную продукцию",
                "Производство мяса в Китае"
              ].map((suggestion) => (
                <Button
                  key={suggestion}
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    setQuery(suggestion);
                    handleSearch();
                  }}
                  className="border-[#1A4D2E]/30 hover:border-[#1A4D2E] hover:bg-[#1A4D2E]/5"
                  data-testid={`suggestion-${suggestion.slice(0, 20)}`}
                >
                  <TrendingUp className="h-3 w-3 mr-2 text-[#D4A017]" />
                  {suggestion}
                </Button>
              ))}
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-[#1A4D2E] text-white/80 py-6 mt-12">
        <div className="max-w-7xl mx-auto px-6 text-center">
          <p className="text-sm">
            AgroResearch — AI-аналитика на основе данных FAO, World Bank, IMF и OECD
          </p>
          <p className="text-xs mt-2 text-white/50">
            Данные предоставлены международными организациями для информационных целей
          </p>
        </div>
      </footer>
    </div>
  );
}
