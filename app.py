from flask import Flask, render_template, request, jsonify
import requests
import json

app = Flask(__name__)

# Получаем список всех доступных валют
def get_currencies():
    url = "https://api.exchangerate-api.com/v4/latest/USD"
    try:
        response = requests.get(url, timeout=5)
        data = response.json()
        # Берем топ-30 популярных валют + рубль
        popular_currencies = ['USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF', 'CNY', 'RUB']
        all_currencies = list(data['rates'].keys())
        
        # Добавляем популярные в начало
        currencies = popular_currencies + [c for c in all_currencies if c not in popular_currencies]
        return currencies[:50]  # Ограничим 50 валютами для удобства
    except:
        # Если API не работает, возвращаем основные валюты
        return ['USD', 'EUR', 'GBP', 'JPY', 'RUB', 'CNY', 'AUD', 'CAD', 'CHF', 'TRY']

# Получаем актуальные курсы
def get_exchange_rate(from_currency, to_currency, amount=1):
    try:
        url = f"https://api.exchangerate-api.com/v4/latest/{from_currency}"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        if to_currency in data['rates']:
            rate = data['rates'][to_currency]
            converted = amount * rate
            return {
                'success': True,
                'rate': round(rate, 6),
                'converted': round(converted, 2),
                'from': from_currency,
                'to': to_currency,
                'amount': amount,
                'date': data['date']
            }
        else:
            return {'success': False, 'error': 'Валюта не найдена'}
    except Exception as e:
        return {'success': False, 'error': str(e)}

@app.route('/')
def index():
    currencies = get_currencies()
    return render_template('index.html', currencies=currencies)

@app.route('/convert', methods=['POST'])
def convert():
    try:
        amount = float(request.form.get('amount', 1))
        from_currency = request.form.get('from_currency', 'USD')
        to_currency = request.form.get('to_currency', 'RUB')
        
        result = get_exchange_rate(from_currency, to_currency, amount)
        currencies = get_currencies()
        
        return render_template('index.html', 
                             result=result,
                             currencies=currencies,
                             amount=amount,
                             from_currency=from_currency,
                             to_currency=to_currency)
    except:
        return render_template('index.html', 
                             result={'success': False, 'error': 'Ошибка ввода'},
                             currencies=get_currencies())

@app.route('/api/convert')
def api_convert():
    """API для AJAX запросов"""
    try:
        amount = float(request.args.get('amount', 1))
        from_currency = request.args.get('from', 'USD')
        to_currency = request.args.get('to', 'RUB')
        
        result = get_exchange_rate(from_currency, to_currency, amount)
        return jsonify(result)
    except:
        return jsonify({'success': False, 'error': 'Ошибка сервера'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)