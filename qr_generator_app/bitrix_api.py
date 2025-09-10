import requests
import os
from django.conf import settings


class BitrixAPI:
    def __init__(self, domain=None, webhook_token=None):
        self.domain = os.getenv('BITRIX_DOMAIN')
        self.webhook_token  = os.getenv('BITRIX_WEBHOOK_TOKEN')
        self.auth_url = f"https://{self.domain}/rest/{self.webhook_token}"

    def get_products_list(self, search_term=None):
        """Получение списка отваров для автодополнения"""
        url = f"{self.auth_url}/catalog.product.list"
        params = {
            'select': ['ID', 'NAME', 'CODE', 'PRICE'],
            'filter': {'ACTIVE': 'Y'}
        }
        # ищем либо по имени товара, либо по id
        if search_term:
            if search_term.isdigit():
                params['filter']['ID'] = search_term

            else:
                params['filter']['%NAME'] = f'{search_term}%'
        try:
            response = requests.post(url, json=params)
            response.raise_for_status()
            return response.json().get('result',{}).get('products',[])

        except requests.RequestException as e:
            print(f'Ошибка запроса списка товаров: {e}')
            return []

    def get_product_by_id(self, product_id):
        """получение данных конкретного товара"""
        url = f"{self.auth_url}/catalog.product.get"
        params = {'id': product_id}

        try:
            response = requests.post(url, json=params)
            response.raise_for_status()
            return response.json().get('result',{})
        except requests.RequestException as e:
            print(f'Ошибка запроса товара по id {e}' )
            return None