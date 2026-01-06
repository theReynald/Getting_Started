document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("weather-form");
    const status = document.getElementById("status");
    const result = document.getElementById("result");
    const place = document.getElementById("place");
    const desc = document.getElementById("desc");
    const temp = document.getElementById("temp");
    const feels = document.getElementById("feels");
    const hum = document.getElementById("hum");
    const wind = document.getElementById("wind");
    const icon = document.getElementById("icon");

    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        result.hidden = true;
        status.textContent = "Loading weather…";

        const city = document.getElementById("city").value.trim();
        const units = document.getElementById("units").value;

        if (!city) {
            status.textContent = "Please enter a city.";
            return;
        }

        try {
            const url = `/weather?city=${encodeURIComponent(city)}&units=${encodeURIComponent(units)}`;
            const resp = await fetch(url, { headers: { "Accept": "application/json" } });
            const data = await resp.json();
            if (!data.ok) {
                status.textContent = data.error || "Something went wrong.";
                return;
            }
            const w = data.data;
            place.textContent = w.city || city;
            desc.textContent = w.description || "";
            temp.textContent = w.temperature != null ? `${Math.round(w.temperature)}°${units === "metric" ? "C" : "F"}` : "–";
            feels.textContent = w.feels_like != null ? `${Math.round(w.feels_like)}°${units === "metric" ? "C" : "F"}` : "–";
            hum.textContent = w.humidity != null ? `${w.humidity}` : "–";
            wind.textContent = w.wind_speed != null ? `${w.wind_speed}${units === "metric" ? " m/s" : " mph"}` : "–";
            if (w.icon) {
                icon.src = w.icon;
                icon.alt = w.description ? `${w.description} icon` : "Weather icon";
                icon.removeAttribute("aria-hidden");
            } else {
                icon.src = "";
                icon.alt = "";
                icon.setAttribute("aria-hidden", "true");
            }
            result.hidden = false;
            status.textContent = "";
        } catch (err) {
            status.textContent = "Network error or timeout.";
        }
    });
});
