import requests
import time
from urllib.parse import urljoin
import json
from bs4 import BeautifulSoup



def get_hh_page(url, retry_count=2):
    """
    Специальная функция для получения страниц с hh.ru
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Cache-Control': 'max-age=0',
    }

    session = requests.Session()
    session.headers.update(headers)

    for attempt in range(retry_count):
        try:
            print(f"Запрос к hh.ru (попытка {attempt + 1})...")

            response = session.get(
                url,
                timeout=15,
                allow_redirects=True
            )

            print(f"Статус: {response.status_code}")
            print(f"Финальный URL: {response.url}")

            if response.status_code == 200:
                print("✓ Страница успешно получена!")
                return response.text, response.url
            elif response.status_code == 404:
                print("✗ Страница не найдена (404)")
                return None, url
            else:
                print(f"Неожиданный статус: {response.status_code}")

        except requests.exceptions.RequestException as e:
            print(f"Ошибка сети: {e}")

        # Задержка между попытками
        if attempt < retry_count - 1:
            time.sleep(1)

    return None, url


def parse_hh_vacancy(content):
    """
    Парсинг информации о вакансии с hh.ru
    """


    soup = BeautifulSoup(content, 'html.parser')

    # Извлекаем основную информацию
    result = {}

    # Заголовок вакансии
    title_tag = soup.find('h1', {'data-qa': 'vacancy-title'})
    if title_tag:
        result['title'] = title_tag.get_text(strip=True)

    # Зарплата
    salary_tag = soup.find('span', {'data-qa': 'vacancy-salary-compensation-type-gross'})
    if not salary_tag:
        salary_tag = soup.find('span', {'data-qa': 'vacancy-salary-compensation-type-net'})
    if salary_tag:
        result['salary'] = salary_tag.get_text(strip=True)

    # Компания
    company_tag = soup.find('span', {'data-qa': 'bloko-header-2'})
    if company_tag:
        result['company'] = company_tag.get_text(strip=True)

    # Опыт работы
    experience_tag = soup.find('span', {'data-qa': 'vacancy-experience'})
    if experience_tag:
        result['experience'] = experience_tag.get_text(strip=True)

    # Описание вакансии
    description_tag = soup.find('div', {'data-qa': 'vacancy-description'})
    if description_tag:
        result['description'] = description_tag.get_text(strip=True)

    # Ключевые навыки
    skills = []
    skills_tags = soup.find_all('span', {'data-qa': 'bloko-tag__text'})
    for skill_tag in skills_tags:
        skills.append(skill_tag.get_text(strip=True))
    result['skills'] = skills

    return result


# Основной скрипт
if __name__ == "__main__":
    # URL вакансии из вашего примера
    url = "https://spb.hh.ru/vacancy/126277603"

    print("=" * 60)
    print("ПАРСИНГ ВАКАНСИИ С HH.RU")
    print("=" * 60)

    # Получаем содержимое страницы
    content, final_url = get_hh_page(url)

    if content:
        print(f"Размер страницы: {len(content)} символов")

        # Сохраняем полную страницу
        with open("hh_vacancy_full.html", "w", encoding="utf-8") as f:
            f.write(content)
        print("✓ Полная страница сохранена в 'hh_vacancy_full.html'")

        # Парсим информацию о вакансии
        print("\n" + "=" * 40)
        print("ИНФОРМАЦИЯ О ВАКАНСИИ")
        print("=" * 40)

        vacancy_info = parse_hh_vacancy(content)

        if vacancy_info:
            for key, value in vacancy_info.items():
                if key == 'skills' and value:
                    print(f"{key}: {', '.join(value)}")
                else:
                    print(f"{key}: {value}")

            # Сохраняем структурированную информацию
            with open("vacancy_info.json", "w", encoding="utf-8") as f:
                json.dump(vacancy_info, f, ensure_ascii=False, indent=2)
            print("\n✓ Информация о вакансии сохранена в 'vacancy_info.json'")
        else:
            print("Не удалось распарсить информацию о вакансии")

    else:
        print("Не удалось получить содержимое страницы")