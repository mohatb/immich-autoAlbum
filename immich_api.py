"""Immich API client for fetching assets and managing albums."""

import requests
from datetime import datetime
from typing import List, Dict, Optional
import json


class ImmichAPI:
    """Client for interacting with Immich API."""
    
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'X-API-Key': self.api_key,
            'Content-Type': 'application/json'
        })
    
    def test_connection(self) -> bool:
        """Test Immich API availability."""
        try:
            response = self.session.get(f"{self.base_url}/api/server/version")
            print("DEBUG", response.status_code, response.text)
            return response.status_code == 200
        except Exception as e:
            print(f"Connection test failed: {e}")
            return False

    def get_assets_by_date_range(self, start_date: datetime, end_date: datetime) -> List[Dict]:
        """Fetch assets within the specified date range using /api/search/metadata (Immich 1.135)."""
        assets = []
        page = 1
        page_size = 1000

        while True:
            payload = {
                "takenAfter": start_date.isoformat() + "Z",
                "takenBefore": end_date.isoformat() + "Z",
                "withExif": True,
                "page": page,
                "size": page_size,
                "type": "IMAGE",  # You can also use "VIDEO" or remove for both types
            }

            try:
                response = self.session.post(
                    f"{self.base_url}/api/search/metadata",
                    json=payload,
                    headers={
                        "X-API-Key": self.api_key,
                        "Content-Type": "application/json",
                        "Accept": "application/json"
                    }
                )
                print("DEBUG: status", response.status_code)
                print("DEBUG: body", response.text[:500])  # Truncate long output
                response.raise_for_status()

                # Handle cases where response is double-encoded JSON
                try:
                    data = response.json()
                    if isinstance(data, str):
                        data = json.loads(data)
                except Exception as parse_error:
                    print("❌ Failed to parse response JSON:", parse_error)
                    return []

                batch_assets = data.get("assets", {}).get("items", [])
                if not batch_assets:
                    break

                gps_assets = []
                for asset in batch_assets:
                    exif = asset.get("exifInfo") or {}
                    if exif.get("latitude") is not None and exif.get("longitude") is not None:
                        gps_assets.append({
                            "id": asset["id"],
                            "createdAt": asset["fileCreatedAt"],
                            "latitude": exif["latitude"],
                            "longitude": exif["longitude"],
                            "originalFileName": asset.get("originalFileName", ""),
                            "type": asset.get("type", "IMAGE")
                        })

                assets.extend(gps_assets)

                if len(batch_assets) < page_size:
                    break

                page += 1

            except requests.exceptions.RequestException as e:
                print(f"Error fetching assets: {e}")
                break

        print(f"✅ Found {len(assets)} GPS-enabled assets in date range.")
        return assets

    def create_album(self, album_name: str, description: str = "") -> Optional[str]:
        """Create a new album and return its ID."""
        payload = {
            "albumName": album_name,
            "description": description
        }

        try:
            response = self.session.post(
                f"{self.base_url}/api/albums",
                json=payload
            )
            response.raise_for_status()

            album_data = response.json()
            return album_data.get('id')

        except requests.exceptions.RequestException as e:
            print(f"Error creating album '{album_name}': {e}")
            return None

    def add_assets_to_album(self, album_id: str, asset_ids: List[str]) -> bool:
        """Add assets to an existing album."""
        if not asset_ids:
            return True

        payload = {
            "ids": asset_ids
        }

        try:
            response = self.session.put(
                f"{self.base_url}/api/albums/{album_id}/assets",
                json=payload
            )
            response.raise_for_status()
            return True

        except requests.exceptions.RequestException as e:
            print(f"Error adding assets to album: {e}")
            return False

    def update_album_info(self, album_id: str, album_name: str = None, description: str = None) -> bool:
        """Update album name and/or description."""
        payload = {}
        if album_name is not None:
            payload["albumName"] = album_name
        if description is not None:
            payload["description"] = description

        if not payload:
            return True

        try:
            response = self.session.patch(
                f"{self.base_url}/api/albums/{album_id}",
                json=payload
            )
            response.raise_for_status()
            return True

        except requests.exceptions.RequestException as e:
            print(f"Error updating album info: {e}")
            return False

    def get_album_url(self, album_id: str) -> str:
        """Get the web URL for an album."""
        return f"{self.base_url}/albums/{album_id}"
