from flask import Flask, request, jsonify
import requests
from bs4 import BeautifulSoup

app = Flask(__name__)

def scrape_glassdoor_reviews(company_name):
    # WARNING: Scraping Glassdoor may violate their terms of service.
    # This is a simplified example and may not work due to anti-bot measures.
    # In production, use official APIs or data sources if available.

    search_url = f"https://www.glassdoor.com/Reviews/{company_name.replace(' ', '-')}-reviews-SRCH_KE0,{len(company_name)}.htm"
    headers = {
        "User-Agent": "Mozilla/5.0"
    }
    response = requests.get(search_url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    print(response.text)  # Debugging line to see the HTML content
    reviews = []
    review_blocks = soup.find_all('li', class_='empReview')[:10]
    for review in review_blocks:
        role = review.find('span', class_='reviewer').get_text(strip=True) if review.find('span', class_='reviewer') else ''
        date = review.find('time').get_text(strip=True) if review.find('time') else ''
        pros = review.find('span', class_='pros').get_text(strip=True) if review.find('span', class_='pros') else ''
        cons = review.find('span', class_='cons').get_text(strip=True) if review.find('span', class_='cons') else ''
        reviews.append({
            'role': role,
            'date': date,
            'pros': pros,
            'cons': cons
        })
    return reviews

@app.route('/reviews', methods=['GET', 'POST'])
def get_reviews():
    if request.method == 'GET':
        return '''
        <form method="post">
            Company Name: <input name="company_name">
            <input type="submit">
        </form>
        '''
    # Accept form data or JSON
    data = request.form if request.form else request.get_json(silent=True) or {}
    company_name = data.get('company_name')
    if not company_name:
        return jsonify({'error': 'company_name is required'}), 400

    reviews = scrape_glassdoor_reviews(company_name)
    return jsonify({'reviews': reviews})

if __name__ == '__main__':
    app.run(debug=True, port=5056)