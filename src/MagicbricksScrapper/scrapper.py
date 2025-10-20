import asyncio
import math
from urllib.parse import urlencode, urlparse, parse_qs
import aiohttp
from playwright.async_api import async_playwright
import json
import csv  # <--- Added csv import


async def get_page_details(
    url: str,
    page: int,
    resultCount: int,
    session: aiohttp.ClientSession,
    headers: dict,
):
    """
    Fetches data for a single page using the provided aiohttp session.
    Args:
        url (str): url to get details out of
        page (int): which page number of data you are extracting
        resultCount (int): perpage resultCount
        session (ClientSession): aiohttp client session
        header (dict): header for the request
    Return:
        Dictonary | None
    """
    parsed_url = urlparse(url)
    query_params = parse_qs(parsed_url.query)
    start = (page - 1) * resultCount
    query_params["page"] = [str(page)]
    query_params["pstart"] = [str(start)]

    # Rebuild the URL with the new page and pstart parameters
    new_query_string = urlencode(query_params, doseq=True)
    new_url = parsed_url._replace(query=new_query_string).geturl()

    try:
        async with session.get(new_url, headers=headers) as response:
            print(f"Requesting page {page}... Status: {response.status}")
            if response.status == 200:
                return await response.json()
            else:
                print(
                    f"❌ Error on page {page}: Status {response.status}, Reason: {response.reason}"
                )
                return None
    except Exception as e:
        print(f"❌ Exception on page {page}: {e}")
        return None


def process_and_save_as_csv(data: list, filename: str):
    """
    Processes the raw scraped data and saves it as a CSV file.

    Args:
        data (list): A list of property dictionaries.
        filename (str): The name of the output CSV file.
    """
    if not data:
        print("No data to save. Exiting.")
        return

    print(f"💾 Processing and saving data to {filename}...")

    # Define the headers for your CSV file
    headers = [
        "Property Title",
        "Price",
        "Property Type",
        "Bedrooms",
        "Bathrooms",
        "Carpet Area",
        "Furnishing Status",
        "Possession Date",
        "Locality",
        "City",
        "Project Name",
        "Posted By",
        "Contact Name",
        "Company Name",
        "Nearby Landmarks",
        "Property URL",
    ]

    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()

        for prop in data:
            # Extract landmark names, removing the prepended codes
            landmarks_list = prop.get("landmarkDetails", [])
            if landmarks_list:
                # e.g., "19201|Apna Bazar" -> "Apna Bazar"
                cleaned_landmarks = [
                    item.split("|")[1] for item in landmarks_list if "|" in item
                ]
                landmarks_str = "; ".join(cleaned_landmarks)
            else:
                landmarks_str = "N/A"

            # Create a dictionary for the current row
            row = {
                "Property Title": prop.get("propertyTitle", "N/A"),
                "Price": prop.get("priceD", "N/A"),
                "Property Type": prop.get("propTypeD", "N/A"),
                "Bedrooms": prop.get("bedroomD", "N/A"),
                "Bathrooms": prop.get("bathD", "N/A"),
                "Carpet Area": f"{prop.get('carpetArea', 'N/A')} {prop.get('carpAreaUnit', '')}".strip(),
                "Furnishing Status": prop.get("furnishedD", "N/A"),
                "Possession Date": prop.get("possStatusD", "N/A"),
                "Locality": prop.get("lmtDName", "N/A"),
                "City": prop.get("ctName", "N/A"),
                "Project Name": prop.get("prjname", "N/A"),
                "Posted By": prop.get("userType", "N/A"),
                "Contact Name": prop.get("contName", "N/A"),
                "Company Name": prop.get("companyname", "N/A"),
                "Nearby Landmarks": landmarks_str,
                "Property URL": f"https://www.magicbricks.com/{prop.get('seoURL', '')}"
                if prop.get("seoURL")
                else "N/A",
            }
            writer.writerow(row)

    print("✅ Data saved successfully.")


async def scrap(**kwargs):
    """
    Scrapes MagicBricks with dynamic search filters.

    Args:
        **kwargs: Arbitrary keyword arguments that match MagicBricks URL parameters.
                  Example: cityName="Mumbai", bedroom=(2, 3), proptype="Villa"
    Returns:
        Array[residental data]
    """
    # --- Part 1: Dynamically build the URL from arguments ---
    base_url = "https://www.magicbricks.com/property-for-sale/residential-real-estate"

    # Set a default city if none is provided
    kwargs.setdefault("cityName", "New-Delhi")

    query_params = {}
    for key, value in kwargs.items():
        # Only add the parameter if a value was actually provided
        if value:
            # If the value is a list or tuple (like for bedrooms), join it with commas
            if isinstance(value, (list, tuple)):
                query_params[key] = ",".join(map(str, value))
            else:
                query_params[key] = value

    url = f"{base_url}?{urlencode(query_params)}"
    print(f" Scraping with dynamically generated URL: {url}")

    async with async_playwright() as p:
        print("🚀 Launching browser to capture initial API request...")
        try:
            browser = await p.firefox.launch(headless=True)
            page = await browser.new_page()

            async with page.expect_request("**/propertySearch.html**") as request_info:
                await page.goto(url, wait_until="load")
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")

            captured_request = await request_info.value
            print("✅ Captured API Request Details:")
            print(f"   URL: {captured_request.url}")

            response = await captured_request.response()
            if not response or response.status != 200:
                raise Exception(
                    f"Failed to get a valid API response. Status: {response.status if response else 'N/A'}"
                )

            body = await response.json()
            resultPerCount = int(
                body.get("editAdditionalDataBean", {}).get("resultPerPageCount", 30)
            )
            resultCountText = await page.locator(
                "//div[@class='mb-srp__title--text1']"
            ).inner_text()
            resultCount = int(resultCountText.replace(",", "").split(" ")[0])
            if resultCount is None or resultCount <= resultPerCount:
                print(
                    "We are unable to fetch data for this filter\nbecause The Given filter has very less listing/results"
                )
                return []
            api_headers = await captured_request.all_headers()

            print(f"Total Properties Found: {resultCount}")
            print(f"Properties Per Page: {resultPerCount}")

        except Exception as e:
            print(f"❌ Could not complete Playwright setup. Error: {e}")
            return []
        finally:
            if "browser" in locals() and browser:
                await browser.close()

    all_scraped_data = []
    total_pages = math.ceil(resultCount / resultPerCount)
    BATCH_SIZE = 10

    print(f"\n Scraping a total of {total_pages} pages in batches of {BATCH_SIZE}...")
    async with aiohttp.ClientSession() as session:
        for i in range(1, total_pages + 1, BATCH_SIZE):
            start_page = i
            end_page = min(i + BATCH_SIZE - 1, total_pages)
            print(f"--- Preparing Batch: Pages {start_page} to {end_page} ---")

            tasks = [
                get_page_details(
                    url=captured_request.url,
                    page=page_num,
                    resultCount=resultPerCount,
                    session=session,
                    headers=api_headers,
                )
                for page_num in range(start_page, end_page + 1)
            ]
            batch_responses = await asyncio.gather(*tasks)

            for res_data in batch_responses:
                if res_data and "resultList" in res_data:
                    all_scraped_data.extend(res_data["resultList"])

            print(
                f"✅ Batch complete. Total properties scraped so far: {len(all_scraped_data)}"
            )

            if end_page < total_pages:
                print("😴 Sleeping for 1 second...\n")
                await asyncio.sleep(1)

    # --- Part 4: Process and save the results to a file ---
    print(
        f"\n🎉 Scraping finished! Total properties collected: {len(all_scraped_data)}."
    )
    # Changed output filename to .csv
    output_filename = f"scraped_data_{kwargs['cityName']}.csv"

    # Replaced json.dump with the new CSV processing function
    process_and_save_as_csv(all_scraped_data, output_filename)

    return all_scraped_data


if __name__ == "__main__":
    asyncio.run(
        scrap(
            cityName="Mumbai",
            bedroom=(2, 3),
            proptype=("Multistorey-Apartment", "Villa"),
        )
    )
