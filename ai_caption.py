"""AI-powered trip summary generation using OpenAI."""

import openai
from typing import Dict, Optional


class AICaptionGenerator:
    """Generate AI-powered trip summaries using OpenAI."""
    
    def __init__(self, api_key: str):
        self.client = openai.OpenAI(api_key=api_key)
    
    def generate_trip_summary(self, timeline_data: Dict) -> Optional[str]:
        """Generate a trip summary based on timeline data."""
        if not timeline_data or not timeline_data.get('city_timeline'):
            return None
        
        country = timeline_data['country']
        timeline_text = self._format_timeline_for_prompt(timeline_data)
        
        prompt = self._build_prompt(country, timeline_text, timeline_data)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a travel writer who creates engaging, concise summaries of trips. Write in a warm, enthusiastic tone that captures the essence of the journey."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                max_tokens=200,
                temperature=0.7
            )
            
            summary = response.choices[0].message.content.strip()
            return summary
            
        except Exception as e:
            print(f"Error generating AI summary: {e}")
            return None
    
    def _format_timeline_for_prompt(self, timeline_data: Dict) -> str:
        """Format timeline data for the AI prompt."""
        lines = []
        
        for segment in timeline_data['city_timeline']:
            city = segment['city']
            start_date = segment['start_date']
            end_date = segment['end_date']
            days = segment['days']
            
            if days == 1:
                date_str = start_date.strftime('%B %d')
            else:
                if start_date.month == end_date.month:
                    date_str = f"{start_date.strftime('%B %d')}–{end_date.strftime('%d')}"
                else:
                    date_str = f"{start_date.strftime('%B %d')}–{end_date.strftime('%B %d')}"
            
            lines.append(f"• {date_str}: {city} ({days} day{'s' if days > 1 else ''})")
        
        return "\n".join(lines)
    
    def _build_prompt(self, country: str, timeline_text: str, timeline_data: Dict) -> str:
        """Build the prompt for AI generation."""
        total_days = (timeline_data['end_date'].date() - timeline_data['start_date'].date()).days + 1
        asset_count = timeline_data['asset_count']
        city_count = len(timeline_data['city_timeline'])
        
        prompt = f"""Write a brief, engaging summary of a {total_days}-day trip to {country}. 

Trip details:
{timeline_text}

The trip included {asset_count} photos/videos across {city_count} different cities. 

Write 1-2 sentences that capture the essence of this journey, mentioning the key destinations and the overall experience. Keep it concise, warm, and travel-focused. Don't mention the number of photos or technical details."""
        
        return prompt
    
    def generate_fallback_summary(self, timeline_data: Dict) -> str:
        """Generate a simple fallback summary without AI."""
        if not timeline_data:
            return "A memorable journey captured in photos."
        
        country = timeline_data['country']
        cities = [segment['city'] for segment in timeline_data['city_timeline']]
        total_days = (timeline_data['end_date'].date() - timeline_data['start_date'].date()).days + 1
        
        if len(cities) == 1:
            return f"A wonderful {total_days}-day adventure in {cities[0]}, {country}."
        elif len(cities) == 2:
            return f"A {total_days}-day journey through {country}, exploring {cities[0]} and {cities[1]}."
        else:
            city_list = ", ".join(cities[:-1])
            return f"A {total_days}-day adventure across {country}, visiting {city_list}, and {cities[-1]}."
