from bs4 import BeautifulSoup
import requests
import pandas

# Адрес сайта
site_url = "https://webscraper.io"
url = site_url + "/test-sites/e-commerce/static/computers/laptops"

# Формат адреса следующей странице в пагинации
adrNextPage = "?page="

# Имя выходного файла
out_filename = "data.xml"


def fetch_html(target_url: str) -> str:
    try:
        response = requests.get(target_url)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Ошибка при запросе к {target_url}: {e}")
        exit()


html_text = fetch_html(url)

max_pages = int(
    BeautifulSoup(html_text, "lxml")
    .find(class_="pagination")
    .find_all("li")[-2]
    .find("a")
    .text
)

data_map = {}
item_id = 0

for page in range(max_pages):

    cur_url = url + adrNextPage + str(page + 1)
    print(f"Парсинг страницы №: {page + 1}")

    html_text = fetch_html(cur_url)

    items = BeautifulSoup(html_text, "lxml").find_all(
        itemtype="https://schema.org/Product"
    )

    for item in items:

        item_id += 1
        data_map[item_id] = {}

        link = site_url + item.find(itemprop="name")["href"]

        html_text1 = fetch_html(link)

        product = BeautifulSoup(html_text1, "lxml").find(
            itemtype="https://schema.org/Product"
        )

        swatches = product.select("div.swatches button:not([disabled])")

        data_map[item_id]["link"] = link
        data_map[item_id]["name"] = product.find(itemprop="name").text
        data_map[item_id]["description"] = product.find(itemprop="description").text
        data_map[item_id]["ram"] = ", ".join([button.text for button in swatches])
        data_map[item_id]["image"] = site_url + product.find(itemprop="image").get(
            "src"
        )
        data_map[item_id]["price"] = product.find(itemprop="price").text
        data_map[item_id]["currency"] = product.find(itemprop="priceCurrency").get(
            "content"
        )
        data_map[item_id]["reviewCount"] = product.find(itemprop="reviewCount").text
        data_map[item_id]["stars"] = len(product.find_all(class_="ws-icon-star"))


print()
print("Парсинг завершен")
print(f"Обработано {max_pages} страниц")
print(f"Экспортирую данные в файл {out_filename}")

result = []
cur_row = 0

for item_id in data_map.keys():
    result.append([])
    for field_name in data_map[item_id]:
        result[cur_row].append(str(data_map[item_id][field_name]))
    cur_row += 1

columns = list(data_map[item_id].keys())
df = pandas.DataFrame(result, columns=columns)
df.to_xml(out_filename)
