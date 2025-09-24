from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
import time
from bs4 import BeautifulSoup

chrome_options = Options()
driver = webdriver.Chrome(options=chrome_options)

cities = ["Parbhani"]


specialties = [ "Residential Interior Designer","Commercial Interior Designer","Luxury Interior Designer",
    "Sustainable Interior Designer","Modern Architect","Interior Renovation","Architech",
    "Traditional Architect","Landscape Architect","Urban Architect",
    "Interior Designer","Architect Designer","Furniture Designer","Set Designer","Interior Decorator"
]

doctor_names = []
business_names = []
phones = []
addresses = []
ratings = []
reviews = []
websites = []
city_list = []
specialties_list = []

for city in cities:
    for specialty in specialties:
        query = f"{specialty} in {city}"
        print(f"🔍 Searching: {query}")
        driver.get("https://www.google.com/maps")
        time.sleep(3)

        search_box = driver.find_element(By.ID, "searchboxinput")
        search_box.clear()
        search_box.send_keys(query)
        search_box.send_keys(Keys.ENTER)
        time.sleep(5)

        # Wait for results
        WebDriverWait(driver, 15).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "Nv2PK"))
        )

        # Get all results
        results = driver.find_elements(By.CLASS_NAME, "Nv2PK")

        for i in range(len(results)): 
            try:
                # Click listing
                results[i].click()
                WebDriverWait(driver, 15).until(
                    EC.presence_of_element_located((By.CLASS_NAME, "DUwDvf"))
                )
                time.sleep(5)

                # Parse detail page
                detail_soup = BeautifulSoup(driver.page_source, "lxml")

                # --- Name & Business split ---
                full_title = None
                try:
                    full_title = detail_soup.find("h1", class_="DUwDvf").text.strip()
                except:
                    pass

                doctor = None
                business = None
                if full_title:
                    if "Dr" in full_title or "Dr." in full_title:
                        parts = full_title.split("-", 1)
                        doctor = parts[0].strip()
                        if len(parts) > 1:
                            business = parts[1].strip()
                    else:
                        business = full_title

                # --- Other details ---
                try:
                    address = driver.find_element(By.CSS_SELECTOR, "button[data-item-id*='address']").text
                except:
                    address = None
                try:
                    phone = driver.find_element(By.CSS_SELECTOR, "button[data-item-id*='phone']").text
                except:
                    phone = None
                try:
                    website = driver.find_element(By.CSS_SELECTOR, "a[data-item-id*='authority']").get_attribute("href")
                except:
                    website = None
                try:
                    rating = driver.find_element(By.CLASS_NAME, "MW4etd").text
                except:
                    rating = None
                try:
                    review = driver.find_element(By.CLASS_NAME, "UY7F9").text
                except:
                    review = None
                try:
                    specialty = driver.find_element(By.CLASS_NAME, "DkEaL").text
                except:
                    specialty = None


                # Append
                doctor_names.append(doctor)
                business_names.append(business)
                addresses.append(address)
                phones.append(phone)
                ratings.append(rating)
                reviews.append(review)
                websites.append(website)
                city_list.append(city)
                specialties_list.append(specialty)



                # Go back to results
                driver.back()
                WebDriverWait(driver, 10).until(
                    EC.presence_of_all_elements_located((By.CLASS_NAME, "Nv2PK"))
                )
                time.sleep(2)
                results = driver.find_elements(By.CLASS_NAME, "Nv2PK")  # refresh list

            except Exception as e:
                print(f"❌ Error: {e}")
                driver.back()
                time.sleep(2)
                results = driver.find_elements(By.CLASS_NAME, "Nv2PK")

# Save to CSV
df = pd.DataFrame({
    "City": city_list,
    "Specialty": specialties_list,
    "Name": doctor_names,
    "Business": business_names,
    "Address": addresses,
    "Phone": phones,
    "Rating": ratings,
    "Review Count": reviews,
    "Website": websites
})

df.to_csv("doctors_delhi.csv", index=False, encoding="utf-8-sig")
print("✅ Data extraction complete. Saved to doctors_list.csv")

driver.quit()