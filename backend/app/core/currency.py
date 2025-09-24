from typing import Dict, List, Optional, Union
from decimal import Decimal, InvalidOperation
import logging
from iso4217 import Currency
from babel.numbers import format_currency, parse_currency

logger = logging.getLogger(__name__)


class CurrencyManager:
    """Currency management and validation utility"""

    def __init__(self):
        # Supported currencies with their properties
        self.supported_currencies = {
            'USD': {
                'name': 'US Dollar',
                'symbol': '$',
                'decimal_places': 2,
                'thousand_separator': ',',
                'decimal_separator': '.'
            },
            'EUR': {
                'name': 'Euro',
                'symbol': '€',
                'decimal_places': 2,
                'thousand_separator': '.',
                'decimal_separator': ','
            },
            'GBP': {
                'name': 'British Pound',
                'symbol': '£',
                'decimal_places': 2,
                'thousand_separator': ',',
                'decimal_separator': '.'
            },
            'CAD': {
                'name': 'Canadian Dollar',
                'symbol': 'C$',
                'decimal_places': 2,
                'thousand_separator': ',',
                'decimal_separator': '.'
            },
            'AUD': {
                'name': 'Australian Dollar',
                'symbol': 'A$',
                'decimal_places': 2,
                'thousand_separator': ',',
                'decimal_separator': '.'
            },
            'JPY': {
                'name': 'Japanese Yen',
                'symbol': '¥',
                'decimal_places': 0,
                'thousand_separator': ',',
                'decimal_separator': '.'
            },
            'CHF': {
                'name': 'Swiss Franc',
                'symbol': 'CHF',
                'decimal_places': 2,
                'thousand_separator': "'",
                'decimal_separator': '.'
            },
            'CNY': {
                'name': 'Chinese Yuan',
                'symbol': '¥',
                'decimal_places': 2,
                'thousand_separator': ',',
                'decimal_separator': '.'
            }
        }

    def validate_currency_code(self, currency_code: str) -> bool:
        """Validate if currency code is supported"""
        return currency_code.upper() in self.supported_currencies

    def get_currency_info(self, currency_code: str) -> Optional[Dict]:
        """Get currency information"""
        return self.supported_currencies.get(currency_code.upper())

    def normalize_amount(self, amount: Union[str, int, float, Decimal], currency_code: str) -> Decimal:
        """Normalize amount to proper decimal places for the currency"""
        try:
            # Convert to Decimal
            if isinstance(amount, str):
                # Remove currency symbols and formatting
                amount = amount.replace('$', '').replace('€', '').replace('£', '').replace(',', '').strip()
                decimal_amount = Decimal(amount)
            elif isinstance(amount, (int, float)):
                decimal_amount = Decimal(str(amount))
            else:
                decimal_amount = amount

            # Get currency decimal places
            currency_info = self.get_currency_info(currency_code)
            if not currency_info:
                raise ValueError(f"Unsupported currency: {currency_code}")

            # Round to appropriate decimal places
            decimal_places = currency_info['decimal_places']
            return decimal_amount.quantize(Decimal(f'0.{"0" * decimal_places}'))

        except (InvalidOperation, ValueError) as e:
            logger.error(f"Error normalizing amount {amount} for currency {currency_code}: {str(e)}")
            raise ValueError(f"Invalid amount format: {amount}")

    def format_currency(self, amount: Decimal, currency_code: str, locale: str = 'en_US') -> str:
        """Format currency amount according to locale conventions"""
        try:
            if not self.validate_currency_code(currency_code):
                raise ValueError(f"Unsupported currency: {currency_code}")

            # Use Babel for proper locale formatting
            return format_currency(
                amount,
                currency_code,
                locale=locale,
                format='#,##0.00' if currency_code != 'JPY' else '#,##0'
            )

        except Exception as e:
            logger.error(f"Error formatting currency {amount} {currency_code}: {str(e)}")
            # Fallback to basic formatting
            currency_info = self.get_currency_info(currency_code)
            if currency_info:
                return f"{currency_info['symbol']}{amount:.{currency_info['decimal_places']}f}"
            return f"{amount} {currency_code}"

    def parse_currency(self, amount_str: str, currency_code: str, locale: str = 'en_US') -> Decimal:
        """Parse currency string to Decimal"""
        try:
            if not self.validate_currency_code(currency_code):
                raise ValueError(f"Unsupported currency: {currency_code}")

            return parse_currency(amount_str, locale=locale)

        except Exception as e:
            logger.error(f"Error parsing currency {amount_str} {currency_code}: {str(e)}")
            # Fallback to basic parsing
            try:
                # Remove currency symbols and commas
                clean_amount = amount_str.replace('$', '').replace('€', '').replace('£', '').replace(',', '').strip()
                return Decimal(clean_amount)
            except (InvalidOperation, ValueError):
                raise ValueError(f"Could not parse currency amount: {amount_str}")

    def convert_currency(self, amount: Decimal, from_currency: str, to_currency: str, exchange_rates: Optional[Dict[str, Decimal]] = None) -> Decimal:
        """Convert currency using provided exchange rates"""
        try:
            if not self.validate_currency_code(from_currency) or not self.validate_currency_code(to_currency):
                raise ValueError("Unsupported currency code")

            if from_currency == to_currency:
                return amount

            if exchange_rates is None:
                raise ValueError("Exchange rates required for currency conversion")

            # Get exchange rate (relative to USD as base)
            from_rate = exchange_rates.get(from_currency, Decimal('1'))
            to_rate = exchange_rates.get(to_currency, Decimal('1'))

            # Convert: amount / from_rate * to_rate
            converted_amount = (amount / from_rate) * to_rate
            return self.normalize_amount(converted_amount, to_currency)

        except Exception as e:
            logger.error(f"Error converting currency {amount} {from_currency} to {to_currency}: {str(e)}")
            raise ValueError(f"Currency conversion failed: {str(e)}")

    def get_currency_symbol(self, currency_code: str) -> str:
        """Get currency symbol"""
        currency_info = self.get_currency_info(currency_code)
        return currency_info['symbol'] if currency_info else currency_code

    def is_zero_amount(self, amount: Decimal, currency_code: str) -> bool:
        """Check if amount is effectively zero for the currency"""
        normalized = self.normalize_amount(amount, currency_code)
        return normalized == Decimal('0')

    def compare_amounts(self, amount1: Decimal, amount2: Decimal, currency_code: str) -> int:
        """Compare two amounts in the same currency"""
        norm1 = self.normalize_amount(amount1, currency_code)
        norm2 = self.normalize_amount(amount2, currency_code)

        if norm1 < norm2:
            return -1
        elif norm1 > norm2:
            return 1
        else:
            return 0

    def validate_amount_range(self, amount: Decimal, currency_code: str, min_amount: Optional[Decimal] = None, max_amount: Optional[Decimal] = None) -> bool:
        """Validate amount is within allowed range"""
        try:
            normalized = self.normalize_amount(amount, currency_code)

            if min_amount is not None and normalized < min_amount:
                return False

            if max_amount is not None and normalized > max_amount:
                return False

            return True
        except (ValueError, InvalidOperation):
            return False

    def get_currency_list(self) -> List[Dict]:
        """Get list of supported currencies with their info"""
        return [
            {
                'code': code,
                'name': info['name'],
                'symbol': info['symbol'],
                'decimal_places': info['decimal_places']
            }
            for code, info in self.supported_currencies.items()
        ]


class CurrencyValidator:
    """Pydantic currency validator"""

    def __init__(self, supported_currencies: Optional[List[str]] = None):
        self.manager = CurrencyManager()
        self.supported_currencies = supported_currencies or list(self.manager.supported_currencies.keys())

    def validate_currency_code(self, currency_code: str) -> str:
        """Validate and normalize currency code"""
        if not self.manager.validate_currency_code(currency_code):
            raise ValueError(f"Unsupported currency code: {currency_code}")
        return currency_code.upper()

    def validate_amount(self, amount: Union[str, int, float, Decimal], currency_code: str) -> Decimal:
        """Validate and normalize amount"""
        try:
            return self.manager.normalize_amount(amount, currency_code)
        except ValueError as e:
            raise ValueError(str(e))


# Global instances
currency_manager = CurrencyManager()
currency_validator = CurrencyValidator()


def validate_currency_amount(amount: Union[str, int, float, Decimal], currency_code: str) -> Decimal:
    """Validate and normalize currency amount"""
    return currency_validator.validate_amount(amount, currency_code)


def format_currency_amount(amount: Decimal, currency_code: str, locale: str = 'en_US') -> str:
    """Format currency amount for display"""
    return currency_manager.format_currency(amount, currency_code, locale)