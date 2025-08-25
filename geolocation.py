"""Reverse geocoding using OpenStreetMap Nominatim API."""

from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderUnavailable
import time
from typing import Dict, Optional, Tuple
from tqdm import tqdm


class GeolocationService:
    """Service for reverse geocoding GPS coordinates to locations."""
    
    def __init__(self):
        self.geolocator = Nominatim(user_agent="immich-auto-album/1.0")
        self.cache = {}  # Cache to avoid repeated API calls
        self.rate_limit_delay = 1.0  # Nominatim requires 1 second between requests
    
    def _get_cache_key(self, latitude: float, longitude: float) -> str:
        """Generate cache key for coordinates (rounded to reduce cache size)."""
        # Round to ~100m precision to allow cache hits for nearby photos
        lat_rounded = round(latitude, 3)
        lon_rounded = round(longitude, 3)
        return f"{lat_rounded},{lon_rounded}"
    
    def reverse_geocode(self, latitude: float, longitude: float) -> Optional[Dict[str, str]]:
        """Reverse geocode coordinates to get country and city."""
        cache_key = self._get_cache_key(latitude, longitude)
        
        # Check cache first
        if cache_key in self.cache:
            return self.cache[cache_key]
        
        try:
            # Add rate limiting
            time.sleep(self.rate_limit_delay)
            
            location = self.geolocator.reverse(
                f"{latitude}, {longitude}",
                language='en',
                timeout=10
            )
            
            if location and location.raw:
                address = location.raw.get('address', {})
                
                # Extract country
                country = (
                    address.get('country') or
                    address.get('country_name') or
                    'Unknown Country'
                )
                
                # Extract city (try multiple fields)
                city = (
                    address.get('city') or
                    address.get('town') or
                    address.get('village') or
                    address.get('municipality') or
                    address.get('county') or
                    address.get('state') or
                    'Unknown City'
                )
                
                result = {
                    'country': country,
                    'city': city,
                    'display_name': location.address
                }
                
                # Cache the result
                self.cache[cache_key] = result
                return result
        
        except (GeocoderTimedOut, GeocoderUnavailable) as e:
            print(f"Geocoding failed for {latitude}, {longitude}: {e}")
        except Exception as e:
            print(f"Unexpected error during geocoding: {e}")
        
        # Return unknown location if geocoding fails
        result = {
            'country': 'Unknown Country',
            'city': 'Unknown City',
            'display_name': f"Unknown Location ({latitude}, {longitude})"
        }
        self.cache[cache_key] = result
        return result
    
    def batch_reverse_geocode(self, coordinates: list) -> Dict[str, Dict[str, str]]:
        """Reverse geocode a batch of coordinates with progress bar."""
        results = {}
        
        print("🌍 Reverse geocoding coordinates...")
        
        for coord_key, (lat, lon) in tqdm(coordinates, desc="Geocoding"):
            location_info = self.reverse_geocode(lat, lon)
            if location_info:
                results[coord_key] = location_info
        
        print(f"✅ Geocoded {len(results)} locations")
        return results
    
    def get_country_flag_emoji(self, country: str) -> str:
        """Get flag emoji for country (basic implementation)."""
        # Simple mapping for common countries
        country_flags = {
            'Malaysia': '🇲🇾',
            'Thailand': '🇹🇭',
            'Singapore': '🇸🇬',
            'Indonesia': '🇮🇩',
            'Philippines': '🇵🇭',
            'Vietnam': '🇻🇳',
            'Japan': '🇯🇵',
            'South Korea': '🇰🇷',
            'China': '🇨🇳',
            'India': '🇮🇳',
            'United States': '🇺🇸',
            'United Kingdom': '🇬🇧',
            'France': '🇫🇷',
            'Germany': '🇩🇪',
            'Italy': '🇮🇹',
            'Spain': '🇪🇸',
            'Australia': '🇦🇺',
            'Canada': '🇨🇦',
            'Brazil': '🇧🇷',
            'Mexico': '🇲🇽',
            'Netherlands': '🇳🇱',
            'Switzerland': '🇨🇭',
            'Austria': '🇦🇹',
            'Belgium': '🇧🇪',
            'Portugal': '🇵🇹',
            'Greece': '🇬🇷',
            'Turkey': '🇹🇷',
            'Egypt': '🇪🇬',
            'South Africa': '🇿🇦',
            'New Zealand': '🇳🇿',
            'Norway': '🇳🇴',
            'Sweden': '🇸🇪',
            'Denmark': '🇩🇰',
            'Finland': '🇫🇮'
        }
        
        return country_flags.get(country, '🌍')  # Default to world emoji
