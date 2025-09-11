from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
import qrcode
from io import BytesIO
import base64
from django.core.signing import Signer, SignatureExpired
import requests
import json

from integration_utils.vendors.telegram.vendor.ptb_urllib3.urllib3.packages.six import print_
from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth
import bitrix_app_2_app.settings as settings


signer = Signer()
@main_auth(on_start=True, set_cookie=True)
def index(request):
    return render(request, 'generate_form.html')

@main_auth(on_cookies=True)
def index_after(request):
    return render(request, 'generate_form.html')


@main_auth(on_cookies=True)
def generate_qr_form(request):
    """главная страница с формой генерации QR-кода"""
    if request.method == 'POST':
        product_search_term = request.POST.get('product_search_term')
        # method = 'crm.product.get'
        method = 'catalog.product.get'
        params = {}
        try:
            if product_search_term:
                if product_search_term.isdigit():
                    print(f'Ищем товар по id: {product_search_term}')
                    params = {'id': product_search_term}

                else:
                    print(f'Ищем товар по имени: {product_search_term}')
                    params = {'name': product_search_term}

            api_response = request.bitrix_user_token.call_api_method(method, params)
            # print('>> ОТЛАДОЧНАЯ ИНФОРМАЦИЯ - json ПРОДУКТА: ', api_response)
            product_data = api_response['result']['product']
            # print('>> ответ api получен: ', product_data)
            if not product_data:
                return HttpResponse('Товар не найден', status=404)

            # Создаем подписанную ссылку
            signed_data = signer.sign(f"product_{product_data['id']}")
            secure_token = base64.urlsafe_b64encode(signed_data.encode()).decode()

            product_url = request.build_absolute_uri(f'/product/{secure_token}/')
            print('>> url продукта сгенерирована')

            # Генерируем QR-код
            qr = qrcode.QRCode(version=None,box_size=10, border=4)
            qr.add_data(product_url)
            qr.make(fit=True)

            print('>> qr-код  сгенерирован')

            img = qr.make_image(fill_color="black", back_color="white")
            buffer = BytesIO()
            img.save(buffer)
            qr_image = base64.b64encode(buffer.getvalue()).decode()
            print('>> qr-код в экспортирован в изображение')

            context = {
                'product': product_data,
                'qr_image': qr_image,
                'product_url': product_url
            }
            print('>> переход на страницу с qr-кодом')
            return render(request, 'qr_result.html', context)
        except Exception as e:
            return HttpResponse(f'Ошибка получения товара {e}', status=500)
    # GET запрос - нам такое нельзя
    return HttpResponse("Ошибка 405: метод не разрешен", status=405)

# @main_auth(on_cookies=True)
def product_view(request, token):
    try:
        decoded_token = base64.urlsafe_b64decode(token.encode()).decode()
        original_data = signer.unsign(decoded_token)

        if original_data.startswith('product_'):
            product_id = original_data.split('_')[1]
            print('получен product_id:', product_id)
            webhook_url_description = f"{settings.BITRIX_WEBHOOK_TOKEN}catalog.product.get.json"
            params = {
                'id': product_id,
                'select': ['id', 'name', 'detailPicture', 'code', 'previewPicture', 'detailText']
            }
            response_description = requests.get(webhook_url_description, params=params, timeout=5)
            data = response_description.json()
            product_data = data.get('result')
            print('получили ответ-описание от  вебхука')
            # проверка ответа
            if response_description.status_code != 200:
                return HttpResponse("Ошибка Bitrix", status=500)
            # получение изображения
            webhook_url_image = f"{settings.BITRIX_WEBHOOK_TOKEN}catalog.productImage.list.json"
            params = {
                'productId': product_id
            }
            response_image = requests.get(webhook_url_image, params=params, timeout=5)

            print('>> получен ответ API на изображение:')
            image_data = response_image.json()
            print('>> перевод ответа API в json')
            if not response_image:
                return HttpResponse("Изображение не найдено", status=404)
            product_data['product']['previewPicture'] = image_data.get('result').get('productImages')[0].get('detailUrl')
            print('>> перевели ответ вебхука в json:')
            return render(request, 'product_detail.html', product_data)

        return HttpResponse("Неверная ссылка", status=404)
    except Exception as e:
        return HttpResponse(f'Ошибка при обработке ссылки: {e}', status=500)

# {
#    "active":"Y",
#    "available":"Y",
#    "bundle":"N",
#    "code":"kniga_vlastelin_kolets_avtor_dzh_r_r_tolkin_19",
#    "createdBy":1,
#    "dateActiveFrom":"None",
#    "dateActiveTo":"None",
#    "dateCreate":"2025-09-10T16:44:07+03:00",
#    "detailPicture":"None",
#    "detailText":"Книга &quot;Властелин Колец&quot;. Автор Дж. Р. Р. Толкин. Это эпическое произведение, которое стало классикой жанра фэнтези. История о борьбе добра и зла, дружбе, храбрости и самопожертвовании. Книга погружает читателя в удивительный мир Средиземья, полный магии, приключений и незабываемых персонажей.<br>\n<br>",
#    "detailTextType":"html",
#    "iblockId":15,
#    "iblockSection":"None",
#    "iblockSectionId":"None",
#    "id":1,
#    "modifiedBy":1,
#    "name":"Книга \"Властелин Колец\". Автор Дж. Р. Р. Толкин. (1954)",
#    "previewPicture":"None",
#    "previewText":"None",
#    "previewTextType":"text",
#    "property45":"None",
#    "sort":500,
#    "timestampX":"2025-09-10T16:45:42+03:00",
#    "type":3,
#    "xmlId":"1"
# }