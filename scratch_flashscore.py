from playwright.sync_api import sync_playwright
import time

def scrape_flashscore():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto("https://www.flashscore.com.tr/voleybol/dunya/uluslar-ligi/puan-durumu/GxFQ67Z9/eslesmeler/")
        
        # Accept cookies if the button exists
        try:
            page.locator("button#onetrust-accept-btn-handler").click(timeout=3000)
        except Exception:
            pass
            
        time.sleep(5)
        
        # Get all text from the main container
        try:
            text = page.locator("#tournament-page-data-draw").inner_text()
            print("DRAW DATA:")
            print(text)
        except Exception:
            text = page.locator(".sportName").inner_text()
            print("SPORT NAME DATA:")
            print(text)
            
        browser.close()

if __name__ == "__main__":
    scrape_flashscore()
