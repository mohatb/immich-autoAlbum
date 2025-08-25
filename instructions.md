# 📸 Immich Auto-Album by Country (Trip Timeline Generator)

## 🎯 Purpose

This Python tool connects to an Immich instance and:
- Filters photo/video assets by a given timeframe.
- Reverse-geocodes GPS coordinates to determine the **country** where each asset was taken.
- Groups all assets by **country**, regardless of city.
- Automatically creates one album per country in Immich, adds assets to it, and optionally includes an **AI-generated album description** summarizing the trip's timeline within that country.
- Outputs a Markdown summary in a clean, readable format.

> ✅ No photo downloads.  
> ✅ No changes to Immich unless `--create-albums` is set.  
> ✅ Album descriptions are generated via GPT (or a local model if integrated).  

---

## 📂 Project Structure

```
immich-auto-album/
├── main.py                   # Entry point
├── config.py                 # CLI & .env config loader
├── immich_api.py             # Auth, asset queries, album creation
├── geolocation.py            # Reverse geocoding using OpenStreetMap
├── timeline_builder.py       # Build city-by-city timeline for each country
├── ai_caption.py             # Optional: generate AI trip summaries
├── output_writer.py          # Output Markdown summaries
├── requirements.txt
├── .env                      # Secrets (not committed)
└── README.md
```

---

## 📦 Requirements

### Python Packages (`requirements.txt`)
```txt
requests
python-dotenv
tqdm
geopy
openai             # or substitute for local model if preferred
```

---

## 🔐 .env File Example

Create a `.env` file in the root of your project with the following content:

```env
# Immich base URL (no trailing slash)
IMMICH_BASE_URL=https://your.immich.domain

# Immich API key (generate from user settings in Immich)
IMMICH_API_KEY=your_immich_api_key_here

# OpenAI API key (only needed if using --add-descriptions)
OPENAI_API_KEY=your_openai_api_key_here
```

This will be loaded automatically using `python-dotenv`.

---

## 🧪 Example CLI Usage

```bash
python main.py \
  --start "2025-04-01" \
  --end "2025-04-10" \
  --create-albums \
  --add-descriptions \
  --output-format md
```

---

## ⚙️ Main Features

### 1. Timeframe Filter
- Pull only media between `--start` and `--end` (based on `createdAt`)

### 2. Asset Fetch from Immich
- Uses Immich’s GraphQL API to fetch:
  - `id`, `createdAt`, `exifInfo.latitude`, `exifInfo.longitude`

### 3. Reverse Geocoding
- Uses OpenStreetMap (Nominatim) to convert GPS to:
  - Country
  - City (used internally for timeline)

### 4. Grouping Logic
- Group assets **by country**
- Within each country, sort by date and cluster cities/locations into a timeline

### 5. Album Creation
- For each country group:
  - Create album: `Trip to <Country>`
  - Add relevant asset IDs
  - Set album description with AI (optional)

### 6. AI Timeline Description
- Build timeline:
  ```text
  📍 April 1–3: Kuala Lumpur
  📍 April 4–6: Langkawi
  📍 April 7–10: Penang
  ```
- Generate AI summary using GPT prompt:
  > “Summarize this trip across Malaysia using the following city stops and dates…”

### 7. Markdown Output
- Example generated content (one per country):

```markdown
## 🇲🇾 Trip to Malaysia (April 1 – April 10, 2025)

- 📍 April 1–3: Kuala Lumpur
- 📍 April 4–6: Langkawi
- 📍 April 7–10: Penang

A wonderful journey across Malaysia, starting in the bustling capital Kuala Lumpur, continuing with relaxing island views in Langkawi, and ending with heritage-filled walks in Penang.

📸 [View Album](https://your-immich-instance/albums/album-id)
```

---

## 🛠️ Development Steps

### Step 1: Setup
- Create Python virtualenv
- Install dependencies from `requirements.txt`
- Create a `.env` file using the template above

### Step 2: Implement `immich_api.py`
- Authenticate using API key from `.env`
- Fetch assets with date range + GPS metadata
- Create albums via REST API
- Add assets to album and set description

### Step 3: Implement `geolocation.py`
- Use `geopy` + Nominatim to reverse geocode each asset
- Cache lat/lon → city/country to minimize requests

### Step 4: Implement `timeline_builder.py`
- Build a per-country asset map
- Within each country, segment by city + date
- Return a city timeline summary per country

### Step 5: Implement `ai_caption.py`
- Construct prompt with city + date timeline
- Query OpenAI or Ollama
- Return one-paragraph description

### Step 6: Implement `output_writer.py`
- Render Markdown for each country
- Print to stdout or write to file

---

## ✅ Done When...

- [ ] Albums are grouped per country
- [ ] Each album contains assets from all cities in that country
- [ ] Each album has an optional GPT-generated trip description
- [ ] Markdown summary is generated per country
- [ ] `.env` is used to store all API credentials securely
- [ ] No image downloads; only metadata operations
