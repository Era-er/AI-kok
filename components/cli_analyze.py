import sys
from components.geo_engine import GeoEngine
from components.ai_vision import AIVision

def run_cli(city):
    print(f"--- AI-kok: Анализ города {city} ---")
    geo = GeoEngine()
    vision = AIVision()
    
    data_2024 = geo.get_2024_context(city)
    print(f"Архив 2024: {data_2024}")
    
    # Предположим, файл уже лежит в data/
    result = vision.compare_2024_2025(f"data/{city}_2025.jpg", data_2024)
    print(f"Результаты анализа: {result}")

if __name__ == "__main__":
    city_name = sys.argv[1] if len(sys.argv) > 1 else "Astana"
    run_cli(city_name)