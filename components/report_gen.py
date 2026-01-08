class ReportGenerator:
    def generate_official_report(self, city, archive, vision_results):
        """Генерирует финальный структурированный отчет для GUI и API"""
        
        # Вытаскиваем результат анализа воды, который подготовил ai_vision.py
        water_info = vision_results.get("water_analysis", "Анализ гидрологической обстановки: Стабильно.")
        
        report = {
            "location": city,
            "archive_2024": {
                "status": "Архивные данные получены",
                "details": archive
            },
            "analysis_2025": {
                "water_analysis": water_info,
                "status": "Анализ завершен"
            },
            "recommendations": [
                f"Организовать выезд мониторинговой группы в пойму реки {city}.",
                "Проверить готовность гидротехнических сооружений.",
                "Оповестить службы ЧС о возможном повышении уровня воды."
            ]
        }
        return report