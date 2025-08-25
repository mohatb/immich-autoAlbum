"""Output writer for generating Markdown summaries."""

from typing import Dict, List
import sys


class OutputWriter:
    """Writer for generating formatted output summaries."""
    
    def __init__(self, output_format: str = 'md'):
        self.output_format = output_format
    
    def write_summary(self, country_timelines: Dict[str, Dict], 
                     album_urls: Dict[str, str] = None,
                     output_file: str = None):
        """Write complete summary for all countries."""
        if self.output_format == 'md':
            content = self._generate_markdown_summary(country_timelines, album_urls)
        else:
            content = self._generate_text_summary(country_timelines, album_urls)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"📄 Summary written to {output_file}")
        else:
            print("\n" + "="*60)
            print("📸 TRIP SUMMARY")
            print("="*60)
            print(content)
    
    def _generate_markdown_summary(self, country_timelines: Dict[str, Dict], 
                                 album_urls: Dict[str, str] = None) -> str:
        """Generate Markdown formatted summary."""
        lines = []
        lines.append("# 📸 Trip Summary")
        lines.append("")
        
        # Sort countries by start date
        sorted_countries = sorted(
            country_timelines.items(),
            key=lambda x: x[1]['start_date']
        )
        
        for country, timeline_data in sorted_countries:
            flag_emoji = self._get_flag_emoji(country)
            date_range = self._get_date_range_text(timeline_data)
            
            lines.append(f"## {flag_emoji} Trip to {country} ({date_range})")
            lines.append("")
            
            # Add timeline
            timeline_text = self._format_timeline_text(timeline_data)
            if timeline_text:
                lines.append(timeline_text)
                lines.append("")
            
            # Add description if available
            if timeline_data.get('description'):
                lines.append(timeline_data['description'])
                lines.append("")
            
            # Add stats
            asset_count = timeline_data['asset_count']
            city_count = len(timeline_data['city_timeline'])
            lines.append(f"📊 **{asset_count}** photos/videos across **{city_count}** cities")
            lines.append("")
            
            # Add album link if available
            if album_urls and country in album_urls:
                lines.append(f"📸 [View Album]({album_urls[country]})")
                lines.append("")
            
            lines.append("---")
            lines.append("")
        
        return "\n".join(lines)
    
    def _generate_text_summary(self, country_timelines: Dict[str, Dict], 
                             album_urls: Dict[str, str] = None) -> str:
        """Generate plain text summary."""
        lines = []
        lines.append("TRIP SUMMARY")
        lines.append("=" * 50)
        lines.append("")
        
        # Sort countries by start date
        sorted_countries = sorted(
            country_timelines.items(),
            key=lambda x: x[1]['start_date']
        )
        
        for country, timeline_data in sorted_countries:
            date_range = self._get_date_range_text(timeline_data)
            
            lines.append(f"Trip to {country} ({date_range})")
            lines.append("-" * (len(f"Trip to {country} ({date_range})")))
            lines.append("")
            
            # Add timeline
            timeline_text = self._format_timeline_text(timeline_data, plain_text=True)
            if timeline_text:
                lines.append(timeline_text)
                lines.append("")
            
            # Add description if available
            if timeline_data.get('description'):
                lines.append(timeline_data['description'])
                lines.append("")
            
            # Add stats
            asset_count = timeline_data['asset_count']
            city_count = len(timeline_data['city_timeline'])
            lines.append(f"Stats: {asset_count} photos/videos across {city_count} cities")
            lines.append("")
            
            # Add album link if available
            if album_urls and country in album_urls:
                lines.append(f"Album: {album_urls[country]}")
                lines.append("")
            
            lines.append("")
        
        return "\n".join(lines)
    
    def _format_timeline_text(self, timeline_data: Dict, plain_text: bool = False) -> str:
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
            
            if plain_text:
                lines.append(f"  • {date_str}: {city}")
            else:
                lines.append(f"- 📍 {date_str}: {city}")
        
        return "\n".join(lines)
    
    def _get_date_range_text(self, timeline_data: Dict) -> str:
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
    
    def _get_flag_emoji(self, country: str) -> str:
        """Get flag emoji for country."""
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
