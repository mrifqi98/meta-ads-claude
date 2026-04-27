import requests
import json
import os
from datetime import datetime, timedelta

# Ambil dari environment variable
META_TOKEN = os.getenv('META_TOKEN')
AD_ACCOUNT_ID = os.getenv('AD_ACCOUNT_ID')

if not META_TOKEN or not AD_ACCOUNT_ID:
    print("❌ ERROR: META_TOKEN atau AD_ACCOUNT_ID tidak ditemukan!")
    print("Pastikan sudah set di Railway Variables")
    exit(1)

# URL Meta Graph API
url = f"https://graph.instagram.com/v18.0/{AD_ACCOUNT_ID}/ads"

# Parameter untuk ambil data 7 hari terakhir
params = {
    'fields': 'id,name,adset_id,creative,status,updated_time',
    'access_token': META_TOKEN
}

print("📊 Mengambil data iklan dari Meta...")

try:
    response = requests.get(url, params=params)
    response.raise_for_status()

    ads_data = response.json()

    # Ambil insight (performa) untuk setiap ad
    all_ads = []
    for ad in ads_data.get('data', []):
        ad_id = ad['id']

        # Insight URL untuk ambil metrics
        insight_url = f"https://graph.instagram.com/v18.0/{ad_id}/insights"
        insight_params = {
            'fields': 'impressions,clicks,spend,action_type',
            'date_preset': 'last_7d',
            'access_token': META_TOKEN
        }

        insight_response = requests.get(insight_url, params=insight_params)
        insights = insight_response.json().get('data', {})

        ad_with_metrics = {
            'ad_id': ad_id,
            'ad_name': ad.get('name', 'Unknown'),
            'status': ad.get('status', 'unknown'),
            'impressions': insights.get('impressions', 0),
            'clicks': insights.get('clicks', 0),
            'spend': float(insights.get('spend', 0)),
            'ctr': round((insights.get('clicks', 0) / max(insights.get('impressions', 1), 1)) * 100, 2),
            'updated_time': ad.get('updated_time', datetime.now().isoformat())
        }

        all_ads.append(ad_with_metrics)

    # Simpan ke JSON
    with open('ad_performance.json', 'w', encoding='utf-8') as f:
        json.dump(all_ads, f, indent=2, ensure_ascii=False)

    print(f"✅ Berhasil ambil data {len(all_ads)} iklan!")
    print(f"📁 Disimpan di: ad_performance.json")
    print(f"\n📈 Summary:")
    for ad in all_ads:
        print(f"  - {ad['ad_name']}: {ad['impressions']} impressions, {ad['clicks']} clicks, CTR {ad['ctr']}%")

except requests.exceptions.RequestException as e:
    print(f"❌ Error mengambil data: {e}")
    exit(1)
