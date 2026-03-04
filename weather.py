from config import weather_api_key
import aiohttp
import asyncio
from datetime import datetime


async def get_weather_text(city: str) -> str:
	"""Return a Turkish text summary of current weather for `city` using OpenWeatherMap."""
	if not city:
		return "Lütfen bir şehir adı girin. Örnek: nexo weather İstanbul"

	url = (
		"http://api.openweathermap.org/data/2.5/weather"
	)
	params = {
		"q": city,
		"appid": weather_api_key,
		"units": "metric",
		"lang": "tr",
	}

	try:
		async with aiohttp.ClientSession() as session:
			async with session.get(url, params=params, timeout=10) as resp:
				if resp.status != 200:
					data = await resp.json()
					message = data.get("message", "Hava verisi alınamadı.")
					return f"Hata: {message}"
				data = await resp.json()

		name = data.get("name")
		sys = data.get("sys", {})
		country = sys.get("country", "")
		weather = data.get("weather", [{}])[0]
		desc = weather.get("description", "")
		main = data.get("main", {})
		temp = main.get("temp")
		feels = main.get("feels_like")
		humidity = main.get("humidity")
		wind = data.get("wind", {}).get("speed")
		sunrise = sys.get("sunrise")
		sunset = sys.get("sunset")

		def fmt(ts):
			try:
				return datetime.fromtimestamp(ts).strftime("%H:%M")
			except Exception:
				return "-"

		parts = []
		parts.append(f"Hava durumu: {name}, {country}")
		parts.append(f"Açıklama: {desc}")
		if temp is not None:
			parts.append(f"Sıcaklık: {temp}°C (Hissedilen: {feels}°C)")
		if humidity is not None:
			parts.append(f"Nem: {humidity}%")
		if wind is not None:
			parts.append(f"Rüzgar: {wind} m/s")
		if sunrise and sunset:
			parts.append(f"Gün doğumu: {fmt(sunrise)} - Gün batımı: {fmt(sunset)}")

		return "\n".join(parts)

	except asyncio.TimeoutError:
		return "Hava servisi zaman aşımına uğradı."
	except Exception as e:
		return f"Hata oluştu: {str(e)}"
