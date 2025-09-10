# Пример local_settings
# Измените данные на свои

DEBUG = True
ALLOWED_HOSTS = ['*']

from integration_utils.bitrix24.local_settings_class import LocalSettingsClass

TINKOFF_API_KEY = 'your-api-key'
ENDPOINT_TINKOFF = 'your-secret-key'
API_KEY_TINKOFF = 'your-api-key'
SECRET_KEY_TINKOFF = 'your-secret-key'

OPEN_AI_API_KEY = 'your-api-key'

NGROK_URL='56218ef983f3-8301993767665431593.ngrok-free.app'

APP_SETTINGS = LocalSettingsClass(
    portal_domain='b24-p202z0.bitrix24.ru',
    app_domain='127.0.0.1:8000',
    app_name='qr_code_generator',
    salt='wefiewofioiI(IF(Eufrew8fju8ewfjhwkefjlewfjlJFKjewubhybfwybgybHBGYBGF',
    secret_key='wefewfkji4834gudrj.kjh237tgofhfjekewf.kjewkfjeiwfjeiwjfijewf',
    application_bitrix_client_id='local.68c140d58dcb30.00576690',
    application_bitrix_client_secret='767la8XaqRZhkmpxw1uxw9jmY9c1bthaX1nyTNLs3Kb6Fulpmq',
    application_index_path='/',
)

DOMAIN = "56218ef983f3-8301993767665431593.ngrok-free.app"


DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'foodgram',
        'USER': 'postgres',
        'PASSWORD': 'wa3499',
        'HOST': 'localhost',
        'PORT': '5432',
    },
}
# Разрешаем все origins для разработки (ОСТОРОЖНО для продакшена!)
CSRF_TRUSTED_ORIGINS = [
    'https://b24-p202z0.bitrix24.ru',
    'https://*.bitrix24.ru',
    'https://*.bitrix24.com',
]

# Отключаем проверку CSRF для iframe (временно для разработки)
CSRF_COOKIE_SAMESITE = None
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SAMESITE = None
SESSION_COOKIE_SECURE = True

# CORS настройки
CORS_ALLOW_ALL_ORIGINS = True  # Для разработки
CORS_ALLOW_CREDENTIALS = True

# Или более безопасный вариант:
CORS_ALLOWED_ORIGINS = [
    "https://b24-p202z0.bitrix24.ru",
    "https://*.bitrix24.ru",
    "https://*.bitrix24.com",
]
X_FRAME_OPTIONS = 'ALLOW-FROM https://b24-p202z0.bitrix24.ru'
