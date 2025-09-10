from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
import qrcode
from io import BytesIO
import base64
from django.core.signing import Signer, SignatureExpired
from .bitrix_api import BitrixAPI
from .models import QRLink
from integration_utils.bitrix24.bitrix_user_auth.main_auth import main_auth



signer = Signer()
bitrix_api = BitrixAPI()

@main_auth(on_start=True)
def search_products(request):
    """API для поиска товаров для автодополнения"""
    if request.method == 'POST':
        search_term = request.POST.get('search', '')
        products = bitrix_api.get_products_list(search_term)
        return JsonResponse({'products': products})
    return JsonResponse({'error': 'Неверный метод поиска продукта. Нужен POST'})

@main_auth(on_start=True)
def generate_qr_form(request):
    """главная страница с формой генерации QR-кода"""
    if (request.method == 'GET') or (request.method == 'POST' and not request.POST.get('product_id')):
        return render(request, 'generate_form.html')
    if request.method == 'POST' and request.POST.get('product_id'):
        product_id = request.POST.get('product_id')

        # Получаем данные товара
        product_data = bitrix_api.get_product_by_id(product_id)
        if not product_data:
            return HttpResponse("Товар не найден", status=404)

        # Создаем подписанную ссылку
        signed_data = signer.sign(f"product_{product_id}")
        secure_token = base64.urlsafe_b64encode(signed_data.encode()).decode()

        product_url = request.build_absolute_uri(f'/product/{secure_token}/')

        # Генерируем QR-код
        qr = qrcode.QRCode(version=1, box_size=10, border=4)
        qr.add_data(product_url)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer)
        qr_image = base64.b64encode(buffer.getvalue()).decode()

        context = {
            'product': product_data,
            'qr_image': qr_image,
            'product_url': product_url
        }
        return render(request, 'qr_result.html', context)

    return render(request, 'generate_form.html')

def product_view(request, token):
    """страница товара по защищённой ссылке"""
    try:
        decoded_token = base64.urlsafe_b64decode(token.encode()).decode()
        original_data = signer.unsign(decoded_token)

        if original_data.startswith('product_'):
            product_id = original_data.split('_')[1]
            product_data = bitrix_api.get_product_by_id(product_id)
            if product_data:
                return render(request, 'product_detail.html', {'product': product_data})
        return HttpResponse("Неверная ссылка", status=404)
    except Exception as e:
        return HttpResponse(f'Ошибка при обработке ссылки: {e}')