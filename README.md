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

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or download this repository
cd immich-autoAlbum

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file in the root directory:

```env
# Immich base URL (no trailing slash)
IMMICH_BASE_URL=https://your.immich.domain

# Immich API key (generate from user settings in Immich)
IMMICH_API_KEY=your_immich_api_key_here

# OpenAI API key (only needed if using --add-descriptions)
OPENAI_API_KEY=your_openai_api_key_here
```

### 3. Usage

#### Basic usage (dry run - no albums created):
```bash
python main.py --start "2025-04-01" --end "2025-04-10"
```

#### Create albums with AI descriptions:
```bash
python main.py \
  --start "2025-04-01" \
  --end "2025-04-10" \
  --create-albums \
  --add-descriptions \
  --output-format md
```

#### Save output to file:
```bash
python main.py \
  --start "2025-04-01" \
  --end "2025-04-10" \
  --create-albums \
  --output-file trip-summary.md
```

## 📚 CLI Options

| Option | Description | Required | Default |
|--------|-------------|----------|---------|
| `--start` | Start date (YYYY-MM-DD) | Yes | - |
| `--end` | End date (YYYY-MM-DD) | Yes | - |
| `--create-albums` | Create albums in Immich | No | False |
| `--add-descriptions` | Add AI descriptions to albums | No | False |
| `--output-format` | Output format (md/txt) | No | md |
| `--output-file` | Save output to file | No | stdout |

## 🛠️ How It Works

1. **Connect to Immich**: Uses your API key to fetch assets
2. **Filter by Date**: Only processes assets within your specified timeframe
3. **Extract GPS Data**: Filters assets that have GPS coordinates
4. **Reverse Geocoding**: Uses OpenStreetMap to convert coordinates to countries/cities
5. **Group by Country**: Creates one group per country visited
6. **Build Timeline**: Creates a city-by-city timeline for each country
7. **Generate Descriptions**: Uses OpenAI to create trip summaries (optional)
8. **Create Albums**: Creates albums in Immich and adds assets (optional)
9. **Output Summary**: Generates a beautiful Markdown summary

## 📄 Example Output

```markdown
# 📸 Trip Summary

## 🇲🇾 Trip to Malaysia (April 1 – April 10, 2025)

- 📍 April 1–3: Kuala Lumpur
- 📍 April 4–6: Langkawi
- 📍 April 7–10: Penang

A wonderful journey across Malaysia, starting in the bustling capital Kuala Lumpur, continuing with relaxing island views in Langkawi, and ending with heritage-filled walks in Penang.

📊 **45** photos/videos across **3** cities

📸 [View Album](https://your-immich-instance/albums/abc123)

---

## 🇹🇭 Trip to Thailand (April 11 – April 15, 2025)

- 📍 April 11–13: Bangkok
- 📍 April 14–15: Chiang Mai

An exciting adventure through Thailand, exploring the vibrant streets of Bangkok before heading north to the cultural heart of Chiang Mai.

📊 **32** photos/videos across **2** cities

📸 [View Album](https://your-immich-instance/albums/def456)
```

## 🔧 Requirements

- Python 3.8+
- Immich instance with API access
- OpenAI API key (optional, for AI descriptions)
- Assets with GPS/EXIF location data

## 📦 Dependencies

- `requests` - HTTP requests to Immich API
- `python-dotenv` - Environment variable loading
- `tqdm` - Progress bars
- `geopy` - Reverse geocoding via OpenStreetMap
- `openai` - AI description generation (optional)

## 🐛 Troubleshooting

### "No assets found with GPS coordinates"
- Ensure your photos have GPS/location data
- Check that your date range includes photos with location data
- Verify your Immich instance has processed the EXIF data

### "Failed to connect to Immich API"
- Check your `IMMICH_BASE_URL` (no trailing slash)
- Verify your `IMMICH_API_KEY` is correct
- Ensure your Immich instance is accessible

### "Geocoding failed"
- The tool uses OpenStreetMap Nominatim (free)
- Rate limiting may cause some requests to fail
- Failed locations will show as "Unknown Country/City"

## 📝 License

This project is open source. Feel free to modify and distribute.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## ⭐ Features Coming Soon

- [ ] Support for local AI models (Ollama)
- [ ] Custom album naming templates
- [ ] Batch processing for large date ranges
- [ ] Support for additional reverse geocoding services
- [ ] Album thumbnail selection
