from flask import Flask, request, render_template_string
import requests

app = Flask(__name__)

HTML_FORM = """
<!doctype html>
<title>Job Search</title>
<h2>Search Jobs (JSearch API)</h2>
<form method="post" action="/search">
    <input type="text" name="role" placeholder="Enter job role" required>
    <input type="submit" value="Search">
</form>
{% if jobs %}
    <h3>Results:</h3>
    <table border="1" cellpadding="6" cellspacing="0">
        <tr>
            <th>Role Name</th>
            <th>Company</th>
            <th>Location</th>
            <th>Date Posted</th>
            <th>Salary Range</th>
            <th>Link</th>
        </tr>
        {% for job in jobs %}
        <tr>
            <td>{{ job['title'] }}</td>
            <td>{{ job['company'] }}</td>
            <td>{{ job['location'] }}</td>
            <td>{{ job['date_posted'] }}</td>
            <td>{{ job['salary'] }}</td>
            <td><a href="{{ job['link'] }}" target="_blank">View</a></td>
        </tr>
        {% endfor %}
    </table>
{% endif %}
"""

def fetch_jobs_api(role):
    url = "https://jsearch.p.rapidapi.com/search"
    querystring = {"query": role, "page": "1", "num_pages": "1"}
    headers = {
        "X-RapidAPI-Key": "3e0634f9ebmsh12ef8378b124b0cp1228aajsn60f8085d383b",  # Replace with your RapidAPI key
        "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
    }
    resp = requests.get(url, headers=headers, params=querystring)
    jobs = []
    if resp.status_code == 200:
        data = resp.json()
        for job in data.get("data", []):
            country = job.get("job_country", "")
            location = (
                job.get("job_city")
                or job.get("job_location")
                or job.get("job_state")
                or job.get("job_country")
                or ""
            )
    jobs.append({
                    "title": job.get("job_title", "N/A"),
                    "company": job.get("employer_name", "N/A"),
                    "location": location if location else "N/A",
                    "date_posted": job.get("job_posted_at_datetime_utc", "N/A"),
                    "salary": job.get("job_salary", "N/A"),
                    "link": job.get("job_apply_link", "#")
                })
    return jobs

@app.route('/', methods=['GET'])
def home():
    return render_template_string(HTML_FORM, jobs=None)

@app.route('/search', methods=['POST'])
def search():
    role = request.form.get('role', '')
    jobs = fetch_jobs_api(role)
    return render_template_string(HTML_FORM, jobs=jobs)

if __name__ == '__main__':
    app.run(debug=True, port=5054)