"""Build timeline of cities and dates for each country."""

from datetime import datetime, timedelta
from collections import defaultdict, OrderedDict
from typing import Dict, List, Tuple
import re


class TimelineBuilder:
    """Build timeline of cities and dates for each country."""
    
    def __init__(self):
        pass
    
    def group_assets_by_country(self, assets: List[Dict], location_data: Dict[str, Dict[str, str]]) -> Dict[str, List[Dict]]:
        """Group assets by country."""
        country_groups = defaultdict(list)
        
        for asset in assets:
            # Create coordinate key for location lookup
            coord_key = f"{asset['id']}_{asset['latitude']}_{asset['longitude']}"
            location_info = location_data.get(coord_key)
            
            if location_info:
                country = location_info['country']
                asset_with_location = asset.copy()
                asset_with_location['country'] = country
                asset_with_location['city'] = location_info['city']
                country_groups[country].append(asset_with_location)
        
        return dict(country_groups)
    
    def build_country_timeline(self, country_assets: List[Dict]) -> Dict[str, any]:
        """Build timeline for a single country."""
        if not country_assets:
            return {}
        
        # Sort assets by date
        sorted_assets = sorted(country_assets, key=lambda x: datetime.fromisoformat(x['createdAt'].replace('Z', '+00:00')))
        
        # Extract date range
        start_date = datetime.fromisoformat(sorted_assets[0]['createdAt'].replace('Z', '+00:00'))
        end_date = datetime.fromisoformat(sorted_assets[-1]['createdAt'].replace('Z', '+00:00'))
        
        # Group by city and date
        city_timeline = self._build_city_timeline(sorted_assets)
        
        return {
            'country': sorted_assets[0]['country'],
            'start_date': start_date,
            'end_date': end_date,
            'city_timeline': city_timeline,
            'assets': sorted_assets,
            'asset_count': len(sorted_assets)
        }
    
    def _build_city_timeline(self, sorted_assets: List[Dict]) -> List[Dict]:
        """Build a timeline of cities with date ranges."""
        if not sorted_assets:
            return []
        
        # Group assets by city and date
        city_dates = defaultdict(list)
        
        for asset in sorted_assets:
            city = asset['city']
            asset_date = datetime.fromisoformat(asset['createdAt'].replace('Z', '+00:00')).date()
            city_dates[city].append(asset_date)
        
        # Build timeline segments
        timeline = []
        
        for city, dates in city_dates.items():
            dates.sort()
            start_date = min(dates)
            end_date = max(dates)
            
            timeline.append({
                'city': city,
                'start_date': start_date,
                'end_date': end_date,
                'days': (end_date - start_date).days + 1,
                'asset_count': len([a for a in sorted_assets if a['city'] == city])
            })
        
        # Sort timeline by start date
        timeline.sort(key=lambda x: x['start_date'])
        
        return timeline
    
    def format_timeline_text(self, timeline_data: Dict) -> str:
        """Format timeline data into readable text."""
        if not timeline_data or not timeline_data.get('city_timeline'):
            return ""
        
        lines = []
        
        for segment in timeline_data['city_timeline']:
            city = segment['city']
            start_date = segment['start_date']
            end_date = segment['end_date']
            
            if start_date == end_date:
                date_str = start_date.strftime('%B %d')
            else:
                if start_date.month == end_date.month:
                    date_str = f"{start_date.strftime('%B %d')}–{end_date.strftime('%d')}"
                else:
                    date_str = f"{start_date.strftime('%B %d')}–{end_date.strftime('%B %d')}"
            
            lines.append(f"📍 {date_str}: {city}")
        
        return "\n".join(lines)
    
    def get_date_range_text(self, timeline_data: Dict) -> str:
        """Get formatted date range for the entire trip."""
        if not timeline_data:
            return ""
        
        start_date = timeline_data['start_date']
        end_date = timeline_data['end_date']
        
        if start_date.date() == end_date.date():
            return start_date.strftime('%B %d, %Y')
        elif start_date.month == end_date.month and start_date.year == end_date.year:
            return f"{start_date.strftime('%B %d')} – {end_date.strftime('%d, %Y')}"
        elif start_date.year == end_date.year:
            return f"{start_date.strftime('%B %d')} – {end_date.strftime('%B %d, %Y')}"
        else:
            return f"{start_date.strftime('%B %d, %Y')} – {end_date.strftime('%B %d, %Y')}"
