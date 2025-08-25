import argparse
import os
from dotenv import load_dotenv
from datetime import datetime


class Config:
    def __init__(self):
        load_dotenv()
        self.args = self._parse_args()

        self.immich_base_url = os.getenv('IMMICH_BASE_URL')
        self.immich_api_key = os.getenv('IMMICH_API_KEY')
        self.openai_api_key = os.getenv('OPENAI_API_KEY')

        if not self.immich_base_url:
            raise ValueError("IMMICH_BASE_URL is required in .env file")
        if not self.immich_api_key:
            raise ValueError("IMMICH_API_KEY is required in .env file")
        if self.args.add_descriptions and not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY is required when using --add-descriptions")

    def _parse_args(self):
        parser = argparse.ArgumentParser(description="Create Immich albums by country from trip timeline")
        parser.add_argument('--start', required=True, help='Start date in YYYY-MM-DD format')
        parser.add_argument('--end', required=True, help='End date in YYYY-MM-DD format')
        parser.add_argument('--create-albums', action='store_true', help='Create albums in Immich')
        parser.add_argument('--add-descriptions', action='store_true', help='Add AI-generated descriptions to albums')
        parser.add_argument('--output-format', choices=['md', 'txt'], default='md', help='Output format')
        parser.add_argument('--output-file', help='Output file path (default: stdout)')
        parser.add_argument('--exclude-countries', help='Comma-separated list of countries to exclude (e.g. "Jordan,Syria")')
        parser.add_argument('--dry-run', action='store_true', help='Do not make any changes to Immich')
        parser.add_argument('--yes', action='store_true', help='Automatically confirm all prompts (non-interactive)')
        return parser.parse_args()

    def validate_dates(self):
        try:
            start_date = datetime.strptime(self.args.start, '%Y-%m-%d')
            end_date = datetime.strptime(self.args.end, '%Y-%m-%d')
            if start_date >= end_date:
                raise ValueError("Start date must be before end date")
            return start_date, end_date
        except ValueError as e:
            raise ValueError(f"Invalid date format. Use YYYY-MM-DD: {e}")
