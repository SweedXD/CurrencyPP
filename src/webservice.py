import urllib
import urllib.request as request
import json
import math


def validate_rates(data, expected_base=None):
    if not isinstance(data, dict):
        raise ValueError('Exchange-rate service returned invalid JSON')

    if expected_base is not None:
        if data.get('base_code') != expected_base:
            raise ValueError('Exchange-rate service returned invalid {} base'.format(expected_base))

    rates = data.get('rates')
    if not isinstance(rates, dict):
        raise ValueError('Exchange-rate service returned invalid rates')

    currencies = {}
    for code, price in rates.items():
        if (not isinstance(code, str) or not code or
                not isinstance(price, (int, float)) or isinstance(price, bool)):
            continue
        price = float(price)
        if math.isfinite(price) and price > 0:
            currencies[code.upper()] = {'name': code.upper(), 'price': price}

    if not currencies:
        raise ValueError('Exchange-rate service returned no usable rates')
    return currencies


class FreeExchangeRates():

    url = 'https://open.er-api.com/v6/latest/USD'

    def __init__(self, plugin):
        self.plugin = plugin

    def build_request(self):
        return self.url

    def load_from_url(self):
        self.plugin.logger.info("loading from free exchange-rate service...")
        opener = request.build_opener()
        opener.addheaders = [("User-agent", "Mozilla/5.0")]

        requestURL = self.build_request()

        with opener.open(requestURL, timeout=10) as conn:
            response = conn.read()

        data = json.loads(response)
        if data.get('result') != 'success':
            raise ValueError(
                'Exchange-rate service returned {}'.format(data.get('result', 'an invalid response')))
        if data.get('base_code') != 'USD' or not isinstance(data.get('rates'), dict):
            raise ValueError('Exchange-rate service returned invalid USD rates')

        currencies = validate_rates(data, 'USD')

        return currencies, data['time_last_update_unix']


class OpenExchangeRates():

    url = 'https://openexchangerates.org/api/latest.json'

    def __init__(self, plugin, app_id):
        self.plugin = plugin
        self.app_id = app_id

    def build_request(self, parameters):
        return self.url + '?' + urllib.parse.urlencode(parameters)

    def load_from_url(self):
        self.plugin.logger.info("loading from API...")
        opener = request.build_opener()

        params = {'app_id': self.app_id,
                  'show_alternative': True}

        requestURL = self.build_request(params)

        with opener.open(requestURL, timeout=10) as conn:
            response = conn.read()

        data = json.loads(response)
        if not isinstance(data, dict) or data.get('error'):
            raise ValueError('OpenExchangeRates returned an invalid response')
        currencies = validate_rates(data)

        return currencies, data['timestamp']
