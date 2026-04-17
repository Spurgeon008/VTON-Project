import { useEffect, useMemo, useRef, useState } from "react";

import { getWeatherOutfitRecommendation } from "../services/productService";

const WEATHER_DESCRIPTIONS = {
	0: "Clear sky",
	1: "Mostly clear",
	2: "Partly cloudy",
	3: "Overcast",
	45: "Fog",
	48: "Rime fog",
	51: "Light drizzle",
	53: "Drizzle",
	55: "Dense drizzle",
	61: "Light rain",
	63: "Rain",
	65: "Heavy rain",
	71: "Light snow",
	73: "Snow",
	75: "Heavy snow",
	80: "Rain showers",
	81: "Heavy showers",
	82: "Violent showers",
	95: "Thunderstorm",
};

function WeatherStore() {
	const [weather, setWeather] = useState(null);
	const [weatherLoading, setWeatherLoading] = useState(true);
	const [weatherError, setWeatherError] = useState("");
	const [locationText, setLocationText] = useState("Detecting location...");
	const [queryLocation, setQueryLocation] = useState("");
	const [queryCondition, setQueryCondition] = useState("Clear sky");
	const [queryTemperature, setQueryTemperature] = useState(26);
	const [querySource, setQuerySource] = useState("auto");
	const [aiRecommendation, setAiRecommendation] = useState(null);
	const [aiLoading, setAiLoading] = useState(false);
	const [aiError, setAiError] = useState("");
	const autoTriggeredRef = useRef(false);

	const applyWeatherToQuery = (nextWeather, label, source = "auto") => {
		setQueryTemperature(Math.round(nextWeather.temperature_2m));
		setQueryCondition(WEATHER_DESCRIPTIONS[nextWeather.weather_code] || "Condition unavailable");
		setLocationText(label);
		setQueryLocation(label);
		setQuerySource(source);
	};

	const fetchWeatherByCoords = async (lat, lon, label, source = "auto") => {
		const response = await fetch(
			`https://api.open-meteo.com/v1/forecast?latitude=${lat}&longitude=${lon}&current=temperature_2m,apparent_temperature,weather_code,wind_speed_10m,is_day&timezone=auto`
		);

		if (!response.ok) {
			throw new Error("Weather API unavailable");
		}

		const data = await response.json();
		const currentWeather = data.current;
		if (!currentWeather) {
			throw new Error("Current weather unavailable");
		}

		setWeather(currentWeather);
		setWeatherError("");
		applyWeatherToQuery(currentWeather, label, source);
	};

	useEffect(() => {
		let active = true;

		const fetchWeather = async (lat, lon, label) => {
			try {
				if (!active) {
					return;
				}
				await fetchWeatherByCoords(lat, lon, label, "auto");
			} catch {
				if (active) {
					setWeatherError("Unable to load current weather.");
				}
			} finally {
				if (active) {
					setWeatherLoading(false);
				}
			}
		};

		if (!navigator.geolocation) {
			fetchWeather(12.9716, 77.5946, "Bengaluru fallback");
			return () => {
				active = false;
			};
		}

		navigator.geolocation.getCurrentPosition(
			(position) => {
				const lat = position.coords.latitude;
				const lon = position.coords.longitude;
				fetchWeather(lat, lon, `${lat.toFixed(2)}, ${lon.toFixed(2)}`);
			},
			() => {
				fetchWeather(12.9716, 77.5946, "Bengaluru fallback");
			},
			{ enableHighAccuracy: false, timeout: 6000 }
		);

		return () => {
			active = false;
		};
	}, []);

	const weatherSummary = useMemo(() => {
		if (!weather) {
			return "Waiting for weather data";
		}
		return WEATHER_DESCRIPTIONS[weather.weather_code] || "Condition unavailable";
	}, [weather]);

	const recommendation = useMemo(() => {
		if (!Number.isFinite(Number(queryTemperature))) {
			return "Load weather to unlock outfit recommendations.";
		}
		if (Number(queryTemperature) <= 16) {
			return "Layer up: jackets, knitted tops, and weather-resistant shoes are best right now.";
		}
		if (Number(queryTemperature) >= 30) {
			return "Keep it light: breathable fabrics and lighter colors will feel better outdoors.";
		}
		return "Balanced weather: smart casual layers and all-day sneakers are ideal now.";
	}, [queryTemperature]);

	const searchLocationWeather = async () => {
		const location = queryLocation.trim();
		if (!location) {
			setWeatherError("Enter a location to search weather.");
			return;
		}

		setWeatherLoading(true);
		setWeatherError("");

		try {
			const geoResponse = await fetch(
				`https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(location)}&count=1&language=en&format=json`
			);
			if (!geoResponse.ok) {
				throw new Error("Location search unavailable");
			}

			const geoData = await geoResponse.json();
			const result = geoData?.results?.[0];
			if (!result) {
				throw new Error("Location not found");
			}

			const label = `${result.name}${result.country ? `, ${result.country}` : ""}`;
			await fetchWeatherByCoords(result.latitude, result.longitude, label, "location-search");
		} catch (error) {
			setWeatherError(error?.message || "Unable to find weather for this location.");
		} finally {
			setWeatherLoading(false);
		}
	};

	const fetchAiRecommendation = async () => {
		const cleanLocation = queryLocation.trim() || locationText;
		const cleanCondition = queryCondition.trim();
		const numericTemperature = Number(queryTemperature);

		if (!cleanLocation || !cleanCondition || Number.isNaN(numericTemperature)) {
			setAiError("Provide location, weather condition, and temperature before asking AI.");
			return;
		}

		try {
			setAiLoading(true);
			setAiError("");
			const result = await getWeatherOutfitRecommendation({
				user_id: "default-user",
				temperature: Math.round(numericTemperature),
				condition: cleanCondition,
				location: cleanLocation,
			});
			setAiRecommendation(result);
		} catch {
			setAiError("Unable to generate AI outfit recommendation.");
		} finally {
			setAiLoading(false);
		}
	};

	useEffect(() => {
		if (!weather || weatherLoading || autoTriggeredRef.current) {
			return;
		}
		autoTriggeredRef.current = true;
		fetchAiRecommendation();
	}, [weather, weatherLoading]);

	return (
		<section className="weather-store-shell">
			<header className="weather-hero">
				<div>
					<p className="eyebrow">Live Climate Smart Shopping</p>
					<h1>Weather Store</h1>
					<p>{recommendation}</p>
				</div>

				<div className="weather-now-card">
					<p className="weather-location">{locationText}</p>
					<p className="status-text">Input mode: {querySource === "manual" ? "Manual values" : "Live weather"}</p>
					{weatherLoading ? <p className="status-text">Loading current weather...</p> : null}
					{weatherError ? <p className="status-text error">{weatherError}</p> : null}
					{weather ? (
						<>
							<p className="weather-temp">{Math.round(weather.temperature_2m)} C</p>
							<p className="weather-summary">{weatherSummary}</p>
							<div className="weather-meta-strip">
								<span>Feels: {Math.round(weather.apparent_temperature)} C</span>
								<span>Wind: {Math.round(weather.wind_speed_10m)} km/h</span>
								<span>{weather.is_day ? "Day" : "Night"}</span>
							</div>
						</>
					) : null}
				</div>
			</header>

			<section className="weather-search-panel">
				<div className="weather-ai-header">
					<h2>Search Location and Ask AI</h2>
					<button
						type="button"
						className="hero-btn secondary"
						onClick={searchLocationWeather}
						disabled={weatherLoading || aiLoading}
					>
						{weatherLoading ? "Searching..." : "Search Location Weather"}
					</button>
				</div>

				<div className="weather-search-grid">
					<label>
						Location
						<input
							type="text"
							placeholder="Dubai, London, Chennai"
							value={queryLocation}
							onChange={(event) => setQueryLocation(event.target.value)}
						/>
					</label>
					<label>
						Weather condition
						<input
							type="text"
							placeholder="sunny, rainy, cloudy"
							value={queryCondition}
							onChange={(event) => {
								setQueryCondition(event.target.value);
								setQuerySource("manual");
							}}
						/>
					</label>
					<label>
						Temperature (C)
						<input
							type="number"
							min="-30"
							max="60"
							value={queryTemperature}
							onChange={(event) => {
								setQueryTemperature(event.target.value);
								setQuerySource("manual");
							}}
						/>
					</label>
				</div>
				<p className="status-text">
					Search by city to prefill live weather, or manually override condition/temperature before asking AI.
				</p>
			</section>

			<section className="weather-ai-panel">
				<div className="weather-ai-header">
					<h2>AI Weather Outfit</h2>
					<button type="button" className="hero-btn primary" onClick={fetchAiRecommendation} disabled={aiLoading}>
						{aiLoading ? "Generating..." : "Ask AI Outfit"}
					</button>
				</div>

				{aiError ? <p className="status-text error">{aiError}</p> : null}

				{aiRecommendation ? (
					<div className="weather-ai-result">
						<p className="status-text">
							Engine: {aiRecommendation.source} | Location: {aiRecommendation.location_used} | Weather: {aiRecommendation.weather_used}
						</p>
						{aiRecommendation.ai_status && aiRecommendation.ai_status !== "used" ? (
							<p className="status-text error">AI status: {aiRecommendation.ai_status} ({aiRecommendation.ai_error || "no details"})</p>
						) : null}
						<div className="ai-outfit-grid">
							{aiRecommendation.outfit?.map((item) => (
								<article key={`${item.component}-${item.product_id}`}>
									<h3>{item.component}</h3>
									{item.product?.image_url ? <img src={item.product.image_url} alt={item.product.name} /> : null}
									<p className="status-text">{item.product?.name || item.product_id}</p>
									<p className="status-text">
										{item.product?.category || "item"} | ${Number(item.product?.price || 0).toFixed(2)}
									</p>
									<p>{item.reason}</p>
								</article>
							))}
						</div>
						<p className="status-text">{aiRecommendation.overall_explanation}</p>
					</div>
				) : null}
			</section>
		</section>
	);
}

export default WeatherStore;
