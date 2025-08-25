from config import Config
from immich_api import ImmichAPI
from geolocation import GeolocationService
from timeline_builder import TimelineBuilder
from ai_caption import AICaptionGenerator
from output_writer import OutputWriter
from tqdm import tqdm
import sys


def main():
    try:
        print("🔧 Loading configuration...")
        config = Config()
        start_date, end_date = config.validate_dates()

        print(f"📅 Date range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")

        print("🔌 Connecting to Immich...")
        immich_api = ImmichAPI(config.immich_base_url, config.immich_api_key)

        if not immich_api.test_connection():
            print("❌ Failed to connect to Immich API")
            sys.exit(1)
        print("✅ Connected to Immich successfully")

        print("📸 Fetching assets with GPS coordinates...")
        assets = immich_api.get_assets_by_date_range(start_date, end_date)
        if not assets:
            print("❌ No assets found with GPS coordinates in the specified date range")
            sys.exit(1)
        print(f"✅ Found {len(assets)} assets with GPS coordinates")

        geo_service = GeolocationService()
        coordinates = [(f"{a['id']}_{a['latitude']}_{a['longitude']}", (a['latitude'], a['longitude'])) for a in assets]
        location_data = geo_service.batch_reverse_geocode(coordinates)
        if not location_data:
            print("❌ No location data could be obtained")
            sys.exit(1)

        timeline_builder = TimelineBuilder()
        country_groups = timeline_builder.group_assets_by_country(assets, location_data)

        if config.args.exclude_countries:
            excluded = set([c.strip() for c in config.args.exclude_countries.split(",")])
            country_groups = {k: v for k, v in country_groups.items() if k not in excluded}

        if not country_groups:
            print("❌ No countries remaining after exclusion")
            sys.exit(1)

        print(f"✅ Found {len(country_groups)} countries:")
        for country, items in country_groups.items():
            print(f"   • {country}: {len(items)} assets")

        country_timelines = {
            country: timeline_builder.build_country_timeline(assets)
            for country, assets in country_groups.items()
        }

        if config.args.add_descriptions:
            print("🤖 Generating AI descriptions...")
            ai_generator = AICaptionGenerator(config.openai_api_key)
            for country, timeline_data in country_timelines.items():
                print(f"   • {country}")
                desc = ai_generator.generate_trip_summary(timeline_data)
                timeline_data['description'] = desc or ai_generator.generate_fallback_summary(timeline_data)

        album_urls = {}

        if config.args.create_albums:
            print("📁 Creating albums in Immich...")

            for country, timeline_data in country_timelines.items():
                album_name = f"[Auto] Trip to {country}"
                description = timeline_data.get('description', '')

                if not config.args.yes:
                    answer = input(f"➡️  Create album '{album_name}'? [Y/n]: ").strip().lower()
                    if answer not in ("", "y", "yes"):
                        print(f"⚠️  Skipping album '{album_name}'")
                        continue

                if config.args.dry_run:
                    print(f"[DRY RUN] Would create album: '{album_name}' with {len(timeline_data['assets'])} assets")
                    album_id = f"dryrun-{country.lower().replace(' ', '-')}"
                else:
                    album_id = immich_api.create_album(album_name, description)

                if album_id and not config.args.dry_run:
                    asset_ids = [a['id'] for a in timeline_data['assets']]
                    success = immich_api.add_assets_to_album(album_id, asset_ids)
                    if success:
                        album_urls[country] = immich_api.get_album_url(album_id)
                        print(f"     ✅ Created album with {len(asset_ids)} assets")
                    else:
                        print(f"     ❌ Failed to add assets to album")
                elif config.args.dry_run:
                    print(f"[DRY RUN] Would add {len(timeline_data['assets'])} assets to '{album_name}'")

        print("📄 Generating summary...")
        output_writer = OutputWriter(config.args.output_format)
        output_writer.write_summary(country_timelines, album_urls, config.args.output_file)

        print("🎉 Done.")

    except KeyboardInterrupt:
        print("\n❌ Cancelled.")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
