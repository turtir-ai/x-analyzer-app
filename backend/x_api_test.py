import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv('X_API_KEY')
API_KEY_SECRET = os.getenv('X_API_KEY_SECRET')

# X API v2 Bearer Token almak için önce developer portalda Bearer Token oluşturmalısın.
# Eğer Bearer Token'ın varsa, onu .env'ye X_BEARER_TOKEN olarak ekle ve aşağıdaki gibi kullan:
# BEARER_TOKEN = os.getenv('X_BEARER_TOKEN')
# headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}

# Eğer Bearer Token'ın yoksa, sadece API Key ve Secret ile doğrudan public endpointlere erişim mümkün değildir.
# X API'de çoğu endpoint için Bearer Token gerekir.

# Örnek: X API v2 ile bir kullanıcının profilini çekmek (Bearer Token ile)
BEARER_TOKEN = os.getenv('X_BEARER_TOKEN')
headers = {"Authorization": f"Bearer {BEARER_TOKEN}"}

username = "msjojos"  # Buraya analiz etmek istediğin kullanıcı adını yaz
url = f"https://api.twitter.com/2/users/by/username/{username}"

response = requests.get(url, headers=headers)
print("Status:", response.status_code)
print("Response:", response.json())
