"""Take screenshots with real images for all 3 diploma projects."""
import os, time
from playwright.sync_api import sync_playwright

BASE = "/Users/mirzoxid/PycharmProjects/PythonProjectDiploma"
SCREENSHOTS = os.path.join(BASE, "screenshots")
TEST = os.path.join(BASE, "test_images")
os.makedirs(SCREENSHOTS, exist_ok=True)

def ss(page, name, full_page=False):
    path = os.path.join(SCREENSHOTS, name)
    page.screenshot(path=path, full_page=full_page)
    print(f"  -> {name}")


def car_damage(browser):
    print("\n=== CAR DAMAGE DETECTOR ===")
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto("http://localhost:3001", wait_until="networkidle", timeout=15000)
    time.sleep(2)
    ss(page, "car_01_main.png")

    # Upload real car damage image
    car_img = os.path.join(TEST, "car_damage_a.jpg")
    page.locator('input[type="file"]').set_input_files(car_img)
    time.sleep(2)
    ss(page, "car_02_uploaded.png")

    # Click Analyze
    page.get_by_text("Analyze 1 Photo").click()
    time.sleep(8)
    ss(page, "car_03_result.png")
    ss(page, "car_03_result_full.png", full_page=True)

    # Scroll to damage table
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    time.sleep(1)
    ss(page, "car_04_damage_table.png")

    # Toggle Original view
    try:
        page.get_by_text("Original").click()
        time.sleep(1)
        ss(page, "car_05_original_view.png")
        page.get_by_text("Annotated").click()
        time.sleep(1)
    except:
        pass

    # Generate Report
    try:
        page.get_by_text("Generate Report").click()
        time.sleep(5)
        ss(page, "car_06_report.png")
        ss(page, "car_06_report_full.png", full_page=True)
    except:
        pass

    # Go back, upload second image (the first good one from existing uploads)
    page.goto("http://localhost:3001", wait_until="networkidle", timeout=15000)
    time.sleep(2)
    good_car = os.path.join(TEST, "car_damage_b.jpg")
    page.locator('input[type="file"]').set_input_files(good_car)
    time.sleep(2)
    page.get_by_text("Analyze 1 Photo").click()
    time.sleep(8)
    ss(page, "car_07_second_result.png")
    ss(page, "car_07_second_full.png", full_page=True)

    ctx.close()


def emotion(browser):
    print("\n=== EMOTION MASK DETECTOR ===")
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto("http://localhost:3002", wait_until="networkidle", timeout=15000)
    time.sleep(2)
    ss(page, "emo_01_main.png")

    # Switch to Upload mode
    try:
        page.get_by_text("Upload").click()
        time.sleep(1)
        ss(page, "emo_02_upload_mode.png")
    except:
        pass

    # Upload man face
    face1 = os.path.join(TEST, "face_man_frontal.jpg")
    fi = page.locator('input[type="file"]').first
    fi.set_input_files(face1)
    time.sleep(6)
    ss(page, "emo_03_man_result.png")
    ss(page, "emo_03_man_full.png", full_page=True)

    # Clear and upload woman
    try:
        page.get_by_text("Clear").click()
        time.sleep(1)
    except:
        try:
            page.get_by_text("Upload Another").click()
            time.sleep(1)
        except:
            pass

    face2 = os.path.join(TEST, "face_woman_smile.jpg")
    fi = page.locator('input[type="file"]').first
    fi.set_input_files(face2)
    time.sleep(6)
    ss(page, "emo_04_woman_result.png")
    ss(page, "emo_04_woman_full.png", full_page=True)

    # Try masked mode
    try:
        page.get_by_text("Masked Mode").click()
        time.sleep(1)
        ss(page, "emo_05_masked.png")
    except:
        pass

    # Upload another in masked mode
    try:
        page.get_by_text("Clear").click()
        time.sleep(1)
    except:
        try:
            page.get_by_text("Upload Another").click()
            time.sleep(1)
        except:
            pass

    try:
        fi = page.locator('input[type="file"]').first
        fi.set_input_files(face1)
        time.sleep(6)
        ss(page, "emo_06_masked_result.png")
        ss(page, "emo_06_masked_full.png", full_page=True)
    except:
        pass

    # Show webcam mode (without actually starting webcam)
    try:
        page.get_by_text("Webcam").click()
        time.sleep(1)
        ss(page, "emo_07_webcam_mode.png")
    except:
        pass

    ctx.close()


def food(browser):
    print("\n=== FOOD CALORIE ESTIMATOR ===")
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto("http://localhost:3003", wait_until="networkidle", timeout=15000)
    time.sleep(2)
    ss(page, "food_01_main.png")

    # Upload salad image
    salad = os.path.join(TEST, "food_salad.jpg")
    fi = page.locator('input[type="file"]').first
    fi.set_input_files(salad)
    time.sleep(5)
    ss(page, "food_02_salad_result.png")
    ss(page, "food_02_salad_full.png", full_page=True)

    # Add to diary
    try:
        btns = page.locator("button")
        for i in range(btns.count()):
            t = (btns.nth(i).text_content() or "").lower()
            if "добав" in t or "add" in t:
                btns.nth(i).click()
                time.sleep(2)
                ss(page, "food_03_added.png")
                break
    except:
        pass

    # Upload pizza
    try:
        # Find a way back to upload
        fi = page.locator('input[type="file"]').first
        pizza = os.path.join(TEST, "pizza.jpg")
        fi.set_input_files(pizza)
        time.sleep(5)
        ss(page, "food_04_pizza_result.png")
        ss(page, "food_04_pizza_full.png", full_page=True)

        # Add pizza to diary too
        btns = page.locator("button")
        for i in range(btns.count()):
            t = (btns.nth(i).text_content() or "").lower()
            if "добав" in t or "add" in t:
                btns.nth(i).click()
                time.sleep(2)
                break
    except:
        pass

    # Upload pasta
    try:
        fi = page.locator('input[type="file"]').first
        pasta = os.path.join(TEST, "food_pasta.jpg")
        fi.set_input_files(pasta)
        time.sleep(5)
        ss(page, "food_05_pasta_result.png")
    except:
        pass

    # Diary tab
    try:
        btns = page.locator("button")
        for i in range(btns.count()):
            t = (btns.nth(i).text_content() or "").lower()
            if "дневник" in t or "diary" in t:
                btns.nth(i).click()
                time.sleep(2)
                ss(page, "food_06_diary.png")
                ss(page, "food_06_diary_full.png", full_page=True)
                break
    except:
        pass

    # Weekly
    try:
        btns = page.locator("button")
        for i in range(btns.count()):
            t = (btns.nth(i).text_content() or "").lower()
            if "недел" in t or "week" in t:
                btns.nth(i).click()
                time.sleep(2)
                ss(page, "food_07_weekly.png", full_page=True)
                break
    except:
        pass

    # Water tracker
    try:
        btns = page.locator("button")
        for i in range(btns.count()):
            t = (btns.nth(i).text_content() or "").lower()
            if "вод" in t or "water" in t:
                btns.nth(i).click()
                time.sleep(2)
                ss(page, "food_08_water.png")
                # Add water
                btns2 = page.locator("button")
                for j in range(btns2.count()):
                    t2 = btns2.nth(j).text_content() or ""
                    if "250" in t2:
                        btns2.nth(j).click()
                        time.sleep(0.5)
                        btns2.nth(j).click()
                        time.sleep(0.5)
                        btns2.nth(j).click()
                        time.sleep(1)
                        ss(page, "food_09_water_added.png")
                        break
                break
    except:
        pass

    # BMI
    try:
        btns = page.locator("button")
        for i in range(btns.count()):
            t = (btns.nth(i).text_content() or "").lower()
            if "имт" in t or "bmi" in t:
                btns.nth(i).click()
                time.sleep(2)
                ss(page, "food_10_bmi.png")
                # Fill form
                inputs = page.locator('input[type="number"]')
                if inputs.count() >= 2:
                    inputs.nth(0).fill("75")
                    inputs.nth(1).fill("175")
                    if inputs.count() >= 3:
                        inputs.nth(2).fill("25")
                    time.sleep(1)
                    # Calculate
                    btns2 = page.locator("button")
                    for j in range(btns2.count()):
                        t2 = (btns2.nth(j).text_content() or "").lower()
                        if "рассч" in t2 or "calc" in t2:
                            btns2.nth(j).click()
                            time.sleep(2)
                            ss(page, "food_11_bmi_result.png")
                            ss(page, "food_11_bmi_full.png", full_page=True)
                            break
                break
    except:
        pass

    ctx.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        car_damage(browser)
        emotion(browser)
        food(browser)
        browser.close()

    print(f"\n=== DONE ===")
    for f in sorted(os.listdir(SCREENSHOTS)):
        if f.endswith(".png"):
            sz = os.path.getsize(os.path.join(SCREENSHOTS, f))
            print(f"  {f} ({sz//1024} KB)")