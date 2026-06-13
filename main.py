import requests
import json
import time

TOKEN_TELEGRAM = "8687756005:AAFxfz5q_Wm9c8HfEy3xYQgRLjIJPHB00BI"
CHAT_ID_TELEGRAM = "5863329833"

def ambil_protokol_baru():
    url = "https://api.llama.fi/protocols"
    try:
        respon = requests.get(url, timeout=10)
        if respon.status_code == 200:
            semua_proyek = respon.json()
            kandidat_airdrop = []
            for proyek in semua_proyek:
                if (proyek.get("token") is None or proyek.get("token") == "No") and proyek.get("tvl", 0) > 500000:
                    kandidat_airdrop.append({
                        "nama": proyek.get("name"),
                        "kategori": proyek.get("category"),
                        "blockchain": proyek.get("chains"),
                        "tvl": proyek.get("tvl"),
                        "situs": proyek.get("url"),
                        "twitter": proyek.get("twitter")
                    })
            return kandidat_airdrop[:3]
        return []
    except:
        return []

def saring_dan_beri_skor(proyek):
    skor = 0
    alasan = []
    tvl = proyek["tvl"]
    if tvl >= 5000000:
        skor += 50
        alasan.append("💰 TVL Sangat Kuat (>5M)")
    elif tvl >= 1000000:
        skor += 30
        alasan.append("💰 TVL Cukup Kuat (>1M)")
    else:
        skor += 15
        alasan.append("💰 TVL Standar (>500K)")
        
    if proyek["twitter"]:
        skor += 30
        alasan.append("🐦 Media Sosial Aktif")
    else:
        skor += 0
        alasan.append("❌ Tidak Ada Twitter")
        
    if len(proyek["blockchain"]) > 1:
        skor += 20
        alasan.append("🌐 Jaringan Multi-chain")
    else:
        skor += 10
        alasan.append("🌐 Jaringan Single-chain")
    return skor, alasan

def kirim_notifikasi_telegram(proyek, skor, rincian):
    pesan = (
        f"🚨 *AIRDROP HIGH-POTENTIAL DETECTED* 🚨\n\n"
        f"▪️ *Nama Proyek:* {proyek['nama'].upper()}\n"
        f"▪️ *Kategori:* {proyek['kategori']}\n"
        f"▪️ *Total TVL (Modal):* ${proyek['tvl']:,} USD\n"
        f"▪️ *Jaringan Blockchain:* {', '.join(proyek['blockchain'])}\n"
        f"▪️ *Situs Resmi:* {proyek['situs'] if proyek['situs'] else 'Tidak tersedia'}\n"
        f"▪️ *Twitter:* @{proyek['twitter'] if proyek['twitter'] else 'Tidak ada'}\n\n"
        f"📊 *Skor Analisis Bot:* {skor}/100\n"
        f"📝 *Analisis Fundamental:*\n"
    )
    for poin in rincian:
        pesan += f"  • {poin}\n"
    pesan += f"\n📢 *Rekomendasi:* Proyek ini punya perputaran uang riil. Sangat layak dicek tugas resminya!"

    url = f"https://api.telegram.org/bot{TOKEN_TELEGRAM}/sendMessage"
    payload = {"chat_id": CHAT_ID_TELEGRAM, "text": pesan, "parse_mode": "Markdown", "disable_web_page_preview": True}
    try: requests.post(url, json=payload)
    except: pass

if __name__ == "__main__":
    print("=== MEMULAI AIRDROP SCANNER BOT ===")
    proyek_terdeteksi = ambil_protokol_baru()
    if proyek_terdeteksi:
        for p in proyek_terdeteksi:
            skor_akhir, rincian = saring_dan_beri_skor(p)
            if skor_akhir >= 60:
                print(f"[+] Sending {p['nama']} to Telegram...")
                kirim_notifikasi_telegram(p, skor_akhir, rincian)
                time.sleep(2)
