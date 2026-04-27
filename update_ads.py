import requests
import json
import os

META_TOKEN = os.getenv('META_TOKEN')
AD_ACCOUNT_ID = os.getenv('AD_ACCOUNT_ID')

print("📤 Membaca ad_rewrites.json...")

try:
    with open('ad_rewrites.json', 'r', encoding='utf-8') as f:
        rewrites = json.load(f)
except FileNotFoundError:
    print("❌ File ad_rewrites.json tidak ditemukan!")
    print("Pastikan sudah jalankan Claude Code terlebih dahulu")
    exit(1)

print(f"📋 Ditemukan {len(rewrites)} iklan yang perlu diupdate")

for ad in rewrites:
    ad_id = ad['ad_id']
    new_headline = ad['new_headline']
    new_body = ad['new_body']

    # Update creative di Meta
    url = f"https://graph.instagram.com/v18.0/{ad_id}"

    data = {
        'name': new_headline[:50],  # Limit 50 char untuk nama ad
        'access_token': META_TOKEN
    }

    try:
        response = requests.post(url, data=data)
        response.raise_for_status()
        print(f"✅ Update: {new_headline[:30]}...")
    except requests.exceptions.RequestException as e:
        print(f"❌ Error update {ad_id}: {e}")

print("\n✅ Selesai! Iklan sudah terupdate di Meta")
