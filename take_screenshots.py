"""Take screenshots of all 3 diploma web applications using Playwright."""
import os
import time
from playwright.sync_api import sync_playwright

BASE = "/Users/mirzoxid/PycharmProjects/PythonProjectDiploma"
SCREENSHOTS = os.path.join(BASE, "screenshots")
os.makedirs(SCREENSHOTS, exist_ok=True)

def screenshot(page, name, full_page=False):
    path = os.path.join(SCREENSHOTS, name)
    page.screenshot(path=path, full_page=full_page)
    print(f"  -> {name}")
    return path


def car_damage_screenshots(browser):
    """Car Damage Detector on port 3001"""
    print("\n=== CAR DAMAGE DETECTOR ===")
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto("http://localhost:3001", wait_until="networkidle", timeout=15000)
    time.sleep(2)
    screenshot(page, "car_01_main_page.png")

    # Upload a test image
    test_img = os.path.join(BASE, "car-damage-detector/backend/uploads/22dbc8c9-49a5-4349-8c57-c62bd05c5f8e_original.jpg")

    # Find file input (might be hidden)
    file_input = page.locator('input[type="file"]')
    if file_input.count() > 0:
        file_input.set_input_files(test_img)
        print("  Uploaded image via file input")
        time.sleep(4)
        screenshot(page, "car_02_uploading.png")
        time.sleep(3)
        screenshot(page, "car_03_analysis_result.png")
        screenshot(page, "car_03_analysis_full.png", full_page=True)

    # Try to find analysis/result elements
    time.sleep(2)
    screenshot(page, "car_04_after_analysis.png", full_page=True)

    # Upload second image
    test_img2 = os.path.join(BASE, "car-damage-detector/backend/uploads/5c16f466-f87f-4318-a111-e6ebb71a0735_original.jpg")
    if file_input.count() > 0:
        try:
            file_input.set_input_files(test_img2)
            time.sleep(4)
            screenshot(page, "car_05_second_image.png", full_page=True)
        except:
            pass

    # Try clicking through steps
    try:
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "отчёт" in btn_text.lower() or "report" in btn_text.lower() or "далее" in btn_text.lower() or "next" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(2)
                screenshot(page, f"car_06_step_next.png", full_page=True)
                break
    except:
        pass

    # Try to generate report
    try:
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "отчёт" in btn_text.lower() or "report" in btn_text.lower() or "pdf" in btn_text.lower() or "генер" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(3)
                screenshot(page, "car_07_report.png", full_page=True)
                break
    except:
        pass

    ctx.close()


def emotion_screenshots(browser):
    """Emotion Mask Detector on port 3002"""
    print("\n=== EMOTION MASK DETECTOR ===")
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto("http://localhost:3002", wait_until="networkidle", timeout=15000)
    time.sleep(2)
    screenshot(page, "emo_01_main_page.png")

    # Try to find upload mode button
    try:
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "upload" in btn_text.lower() or "загруз" in btn_text.lower() or "image" in btn_text.lower() or "фото" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(1)
                screenshot(page, "emo_02_upload_mode.png")
                break
    except:
        pass

    # Upload test image
    test_img = os.path.join(BASE, "emotion-mask-detector/backend/uploads/93682d9c-114d-4ffd-8d2f-7c53bde957cb_annotated.jpg")
    file_input = page.locator('input[type="file"]').first
    if file_input.count() > 0:
        file_input.set_input_files(test_img)
        print("  Uploaded image via file input")
        time.sleep(4)
        screenshot(page, "emo_03_analysis_result.png")
        screenshot(page, "emo_03_analysis_full.png", full_page=True)

    # Upload second image
    test_img2 = os.path.join(BASE, "emotion-mask-detector/backend/uploads/ffbcc287-9911-451a-a7b2-14a561f31c3a_annotated.jpg")
    try:
        # Try to clear and upload again
        clear_btns = page.locator("button")
        for i in range(clear_btns.count()):
            btn_text = clear_btns.nth(i).text_content() or ""
            if "clear" in btn_text.lower() or "очист" in btn_text.lower() or "another" in btn_text.lower() or "друг" in btn_text.lower() or "new" in btn_text.lower():
                clear_btns.nth(i).click()
                time.sleep(1)
                break

        file_input = page.locator('input[type="file"]').first
        if file_input.count() > 0:
            file_input.set_input_files(test_img2)
            time.sleep(4)
            screenshot(page, "emo_04_second_result.png", full_page=True)
    except:
        pass

    # Try masked mode toggle
    try:
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "mask" in btn_text.lower() or "маск" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(1)
                screenshot(page, "emo_05_masked_mode.png")
                break
    except:
        pass

    ctx.close()


def food_screenshots(browser):
    """Food Calorie Estimator on port 3003"""
    print("\n=== FOOD CALORIE ESTIMATOR ===")
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto("http://localhost:3003", wait_until="networkidle", timeout=15000)
    time.sleep(2)
    screenshot(page, "food_01_main_page.png")

    # Upload food image
    test_img = os.path.join(BASE, "food-calorie-estimator/backend/uploads/9ffa47eb-623b-4365-ad7c-9e5348b59a1e.jpg")
    file_input = page.locator('input[type="file"]')
    if file_input.count() > 0:
        file_input.set_input_files(test_img)
        print("  Uploaded food image")
        time.sleep(4)
        screenshot(page, "food_02_recognition_result.png")
        screenshot(page, "food_02_recognition_full.png", full_page=True)

    # Try to add to diary
    try:
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "добав" in btn_text.lower() or "add" in btn_text.lower() or "дневник" in btn_text.lower() or "diary" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(2)
                screenshot(page, "food_03_added_to_diary.png")
                break
    except:
        pass

    # Navigate to diary tab
    try:
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "дневник" in btn_text.lower() or "diary" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(2)
                screenshot(page, "food_04_diary_page.png", full_page=True)
                break
    except:
        pass

    # Navigate to weekly view
    try:
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "недел" in btn_text.lower() or "week" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(2)
                screenshot(page, "food_05_weekly_view.png", full_page=True)
                break
    except:
        pass

    # Navigate to water tracker
    try:
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "вод" in btn_text.lower() or "water" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(2)
                screenshot(page, "food_06_water_tracker.png", full_page=True)
                break
    except:
        pass

    # Add some water
    try:
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "250" in btn_text or "мл" in btn_text.lower() or "ml" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(1)
                buttons.nth(i).click()
                time.sleep(1)
                screenshot(page, "food_07_water_added.png", full_page=True)
                break
    except:
        pass

    # Navigate to BMI calculator
    try:
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "имт" in btn_text.lower() or "bmi" in btn_text.lower() or "калькулятор" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(2)
                screenshot(page, "food_08_bmi_calculator.png", full_page=True)
                break
    except:
        pass

    # Fill BMI form
    try:
        # Try to find weight/height inputs
        inputs = page.locator("input[type='number']")
        if inputs.count() >= 2:
            inputs.nth(0).fill("75")
            inputs.nth(1).fill("175")
            time.sleep(1)
            if inputs.count() >= 3:
                inputs.nth(2).fill("25")
            screenshot(page, "food_09_bmi_filled.png", full_page=True)

            # Click calculate
            buttons = page.locator("button")
            for i in range(buttons.count()):
                btn_text = buttons.nth(i).text_content() or ""
                if "рассч" in btn_text.lower() or "calc" in btn_text.lower() or "вычисл" in btn_text.lower():
                    buttons.nth(i).click()
                    time.sleep(2)
                    screenshot(page, "food_10_bmi_result.png", full_page=True)
                    break
    except:
        pass

    # Upload second food image
    try:
        # Go back to scan tab
        buttons = page.locator("button")
        for i in range(buttons.count()):
            btn_text = buttons.nth(i).text_content() or ""
            if "скан" in btn_text.lower() or "scan" in btn_text.lower():
                buttons.nth(i).click()
                time.sleep(2)
                break

        test_img2 = os.path.join(BASE, "food-calorie-estimator/backend/uploads/f7fca53a-3ade-447f-b339-106c85e02225.jpg")
        file_input = page.locator('input[type="file"]')
        if file_input.count() > 0:
            file_input.set_input_files(test_img2)
            time.sleep(4)
            screenshot(page, "food_11_second_recognition.png", full_page=True)
    except:
        pass

    ctx.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)

        car_damage_screenshots(browser)
        emotion_screenshots(browser)
        food_screenshots(browser)

        browser.close()

    print(f"\n=== DONE ===")
    print(f"Screenshots saved to: {SCREENSHOTS}")
    for f in sorted(os.listdir(SCREENSHOTS)):
        if f.endswith(".png"):
            size = os.path.getsize(os.path.join(SCREENSHOTS, f))
            print(f"  {f} ({size//1024} KB)")