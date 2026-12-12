import os
import sys
import tempfile
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
SRC_DIR = os.path.join(PROJECT_ROOT, 'src')
sys.path.insert(0, SRC_DIR)

from exchange import ExchangeRates, normalize_code
from currencyparser import make_parser, ParserProperties
from webservice import validate_rates


class DummyPlugin:
    class DummyLogger:
        def info(self, *args, **kwargs):
            pass

        def warning(self, *args, **kwargs):
            pass

        def error(self, *args, **kwargs):
            pass

    logger = DummyLogger()


class ExchangeTests(unittest.TestCase):
    def test_normalize_code_is_consistent(self):
        self.assertEqual(normalize_code(' usd '), 'USD')
        self.assertEqual(normalize_code('lira'), 'LIRA')
        self.assertEqual(normalize_code('₺'), '₺')

    def test_rejects_empty_rate_cache(self):
        with tempfile.TemporaryDirectory() as cache_dir:
            cache_file = os.path.join(cache_dir, 'rates.json')
            with open(cache_file, 'w', encoding='utf-8') as file:
                file.write('{"last_update":"2026-01-01T00:00:00","rates":{}}')

            broker = ExchangeRates.__new__(ExchangeRates)
            broker.plugin = DummyPlugin()
            broker._file_path = cache_file
            broker._currencies = {}
            broker._aliases = {}
            with self.assertRaises(ValueError):
                broker.load_from_file()

    def test_webservice_rejects_invalid_prices(self):
        with self.assertRaises(ValueError):
            validate_rates({'base_code': 'USD', 'rates': {'EUR': 'bad'}})


class ParserTests(unittest.TestCase):
    def setUp(self):
        properties = ParserProperties()
        properties.default_cur_in = 'USD'
        properties.default_curs_out = ['EUR']
        properties.aliases = {}
        self.parser = make_parser(properties)

    def test_parses_amount_and_destination(self):
        result = self.parser.parse('100 USD in EUR')
        self.assertEqual(result['sources'][0]['amount'], 100)
        self.assertEqual(result['sources'][0]['currency'], 'USD')
        self.assertEqual(result['destinations'][0]['currency'], 'EUR')

    def test_dot_separator_defaults_the_source_currency(self):
        result = self.parser.parse('5 . EUR')
        self.assertEqual(result['sources'][0]['amount'], 5)
        self.assertEqual(result['sources'][0]['currency'], None)
        self.assertEqual(result['destinations'][0]['currency'], 'EUR')

    def test_dot_separator_with_explicit_source(self):
        result = self.parser.parse('100 GBP . JPY')
        self.assertEqual(result['sources'][0]['amount'], 100)
        self.assertEqual(result['sources'][0]['currency'], 'GBP')
        self.assertEqual(result['destinations'][0]['currency'], 'JPY')


if __name__ == '__main__':
    unittest.main()
