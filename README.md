Of course, Manoj. Here is a professional and well-structured `README.md` file for your project. I've included the disclaimer you requested and formatted it using Markdown.

You can copy and paste this content directly into a `README.md` file in your project's root directory on GitHub.

---

# 🏙️ MagicBricks Property Scraper

This is an asynchronous Python script designed to scrape property listings from [MagicBricks.com](https://www.magicbricks.com/), one of India's leading real estate portals.

The script uses **Playwright** to handle initial page loads and capture the necessary API request details, then leverages **aiohttp** and **asyncio** to fetch data from the API concurrently in batches, making it highly efficient. The final, cleaned data is saved into a user-friendly CSV file.

---

## ⚠️ Disclaimer

This tool is intended for **educational and research purposes only**. It serves as a practical demonstration of advanced web scraping techniques in Python.

- Web scraping may be against the terms of service of some websites. Please review the terms of service of MagicBricks.com before using this script.
- The author is not responsible for any misuse of this tool or for any potential consequences of its use. **Use it responsibly and ethically.**

---

## ✨ Features

- **Dynamic Search Queries**: Easily customize your search by passing parameters like city, number of bedrooms, property type, etc.
- **Asynchronous Scraping**: Utilizes `asyncio` and `aiohttp` for high-speed, non-blocking data fetching.
- **Robust API Capture**: Uses Playwright to simulate a real browser, reliably capturing the internal API calls that websites use to load data.
- **Batched Requests**: Fetches data in configurable batches with a delay to avoid overwhelming the server.
- **Clean CSV Output**: Processes the raw JSON response and saves the most important fields into a structured CSV file for easy analysis.

---

## 🔧 Tech Stack

- **Language**: Python 3.8+
- **Core Libraries**:
  - [**Playwright**](https://playwright.dev/python/): For browser automation and capturing network requests.
  - [**aiohttp**](https://docs.aiohttp.org/): For making asynchronous HTTP requests.
  - [**asyncio**](https://docs.python.org/3/library/asyncio.html): For managing concurrent operations.

---

## ⚙️ Setup and Installation

Follow these steps to get the scraper up and running on your system. Since you're on Arch Linux, the process is straightforward.

**1. Clone the repository:**

```bash
git clone https://github.com/manojpanda3/your-repo-name.git
cd your-repo-name
```

**2. Create a virtual environment (Recommended):**

```bash
python -m venv venv
source venv/bin/activate
```

**3. Install Python dependencies:**
Create a `requirements.txt` file with the following content:

```
aiohttp
playwright
```

Then, install them using pip:

```bash
pip install -r requirements.txt
```

**4. Install Playwright browser binaries:**
The script is configured to use Firefox. Install its binary with this command:

```bash
playwright install firefox
```

---

## 🚀 How to Use

To run the scraper, you can modify the parameters within the `if __name__ == "__main__":` block at the bottom of the script.

**Example Usage:**

The `scrap()` function accepts keyword arguments that correspond to the search filters on the MagicBricks website.

```python
if __name__ == "__main__":
    asyncio.run(
        scrap(
            # City is required. Examples: "Mumbai", "New-Delhi", "Bangalore"
            cityName="Mumbai",

            # Number of bedrooms (can be a tuple for a range or a single number)
            bedroom=(2, 3),

            # Property type (can be a tuple for multiple types)
            proptype=("Multistorey-Apartment", "Villa"),

            # You can add other filters found in the URL, for example:
            # budget="1-Cr-to-2-Cr"
        )
    )
```

**To start scraping, simply run the Python script from your terminal:**

```bash
python your_script_name.py
```

---

## 📊 Output

The script will generate a CSV file in the same directory, named according to the city you scraped (e.g., `scraped_data_Mumbai.csv`).

The CSV file will contain the following columns:

- Property Title
- Price
- Property Type
- Bedrooms
- Bathrooms
- Carpet Area
- Furnishing Status
- Possession Date
- Locality
- City
- Project Name
- Posted By
- Contact Name
- Company Name
- Nearby Landmarks
- Property URL

---

## 👨‍💻 Author

Crafted by **Manoj Kumar Panda**.
