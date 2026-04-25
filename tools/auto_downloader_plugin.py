import os
import shutil
import threading
import time
import zipfile

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait


def wait_for_new_file(download_dir, num_files_before, timeout=60):
    for _ in range(timeout):
        current_files = os.listdir(download_dir)
        if len(current_files) > num_files_before and not any(
            f.endswith(".crdownload") or f.endswith(".part") for f in current_files
        ):
            time.sleep(1.5)
            return True
        time.sleep(1)
    return False


def extract_and_organize_zips(download_dir):
    for filename in os.listdir(download_dir):
        if not filename.endswith(".zip"):
            continue
        zip_path = os.path.join(download_dir, filename)
        try:
            with zipfile.ZipFile(zip_path, "r") as zip_ref:
                for file_info in zip_ref.infolist():
                    if file_info.is_dir():
                        continue
                    parts = file_info.filename.replace("\\", "/").split("/")
                    if len(parts) > 1:
                        relative_path = os.path.join(*parts[1:])
                    else:
                        relative_path = parts[0]
                    target_path = os.path.join(download_dir, relative_path)
                    os.makedirs(os.path.dirname(target_path), exist_ok=True)

                    counter = 1
                    original_target_path = target_path
                    while os.path.exists(target_path):
                        name, ext = os.path.splitext(original_target_path)
                        target_path = f"{name}_{counter}{ext}"
                        counter += 1

                    with zip_ref.open(file_info) as source, open(target_path, "wb") as target:
                        shutil.copyfileobj(source, target)
            os.remove(zip_path)
        except Exception:
            # Keep plugin robust even with corrupted zip.
            pass


def _run(numero_parcelle, target_dir, on_status=None, on_done=None):
    def emit(msg):
        if callable(on_status):
            on_status(msg)

    driver = None
    try:
        if not numero_parcelle:
            if callable(on_done):
                on_done(False, "لا توجد أرقام للتحميل.")
            return

        os.makedirs(target_dir, exist_ok=True)

        options = webdriver.ChromeOptions()
        prefs = {
            "download.default_directory": target_dir,
            "download.prompt_for_download": False,
            "download.directory_upgrade": True,
            "safebrowsing.enabled": True,
            "profile.default_content_settings.popups": 0,
            "profile.content_settings.exceptions.automatic_downloads.*.setting": 1,
        }
        options.add_experimental_option("prefs", prefs)
        options.add_argument("--allow-running-insecure-content")
        options.add_argument("--unsafely-treat-insecure-origin-as-secure=http://157.180.62.250")
        options.add_argument("--disable-features=InsecureDownloadWarnings,BlockInsecureDownloads")

        driver = webdriver.Chrome(options=options)
        wait = WebDriverWait(driver, 15)

        driver.get("http://157.180.62.250/ife/front/index.php")
        emit("🔐 تسجيل الدخول...")
        wait.until(EC.presence_of_element_located((By.ID, "username"))).send_keys("abdelatif.soritopo2@gmail.com")
        password_input = driver.find_element(By.ID, "password")
        password_input.send_keys("abdou2000")
        password_input.send_keys(Keys.RETURN)

        emit("📂 فتح المشروع...")
        wait.until(EC.element_to_be_clickable((By.XPATH, "//a[@title='Ouvrir le projet']"))).click()
        time.sleep(2)

        emit("📁 فتح قسم Livrables...")
        wait.until(EC.element_to_be_clickable((By.XPATH, "//span[@class='title' and contains(text(), 'Livrables')]"))).click()

        emit("⬇️ تحميل MINUTE PV...")
        wait.until(EC.element_to_be_clickable((By.ID, "a_generetion_rapport_minutepv_panel_content"))).click()
        wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@value='parcelle' and @name='optionsRadiosSelectTypeRapportGenererPv']"))).click()
        pv_input = wait.until(EC.visibility_of_element_located((By.ID, "generer_pv_select_parcelle_input")))
        pv_input.clear()
        pv_input.send_keys(numero_parcelle)
        files_before = len(os.listdir(target_dir))
        driver.find_element(By.ID, "rapport_generer_pv_execute_btn").click()
        wait_for_new_file(target_dir, files_before)

        emit("⬇️ تحميل PHOTO A4...")
        wait.until(EC.element_to_be_clickable((By.ID, "a_generetion_rapport_photoa4_panel_content"))).click()
        wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@value='parcelle' and @name='optionsRadiosSelectTypeRapportGenererPhotoA4']"))).click()
        try:
            photo_input = wait.until(EC.visibility_of_element_located((By.ID, "generer_photoA4_select_parcelle_input")))
            photo_input.clear()
            photo_input.send_keys(numero_parcelle)
        except Exception:
            pass
        files_before = len(os.listdir(target_dir))
        driver.find_element(By.ID, "rapport_generer_photoA4_execute_btn").click()
        wait_for_new_file(target_dir, files_before)

        emit("⬇️ تحميل ST284...")
        wait.until(EC.element_to_be_clickable((By.ID, "a_generetion_rapport_st284_panel_content"))).click()
        wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@value='parcelle' and @name='optionsRadiosSelectTypeRapportGenererst284']"))).click()
        try:
            st284_input = wait.until(EC.visibility_of_element_located((By.ID, "generer_st284_select_parcelle_input")))
            st284_input.clear()
            st284_input.send_keys(numero_parcelle)
        except Exception:
            pass
        files_before = len(os.listdir(target_dir))
        driver.find_element(By.ID, "rapport_generer_st284_execute_btn").click()
        wait_for_new_file(target_dir, files_before)

        emit("⬇️ تحميل TAB A...")
        wait.until(EC.element_to_be_clickable((By.ID, "a_generetion_rapport_taba_panel_content"))).click()
        wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@value='parcelle' and @name='optionsRadiosSelectTypeRapportGenererTableauA']"))).click()
        taba_input = wait.until(EC.visibility_of_element_located((By.ID, "generer_tableau_a_select_parcelle_input")))
        taba_input.clear()
        taba_input.send_keys(numero_parcelle)
        files_before = len(os.listdir(target_dir))
        driver.find_element(By.ID, "rapport_generer_tableau_a_execute_btn").click()
        wait_for_new_file(target_dir, files_before)

        emit("⬇️ تحميل ZN...")
        wait.until(EC.element_to_be_clickable((By.ID, "a_generetion_rapport_zn_panel_content"))).click()
        try:
            wait.until(EC.element_to_be_clickable((By.XPATH, "//div[@id='generetion_rapport_zn_panel_content']//input[@value='parcelle']"))).click()
        except Exception:
            pass
        try:
            format_dropdown = wait.until(EC.presence_of_element_located((By.ID, "generer_zn_select_format_input")))
            Select(format_dropdown).select_by_value("zn2")
        except Exception:
            pass
        try:
            zn_input = wait.until(EC.visibility_of_element_located((By.XPATH, "//div[@id='generetion_rapport_zn_panel_content']//input[@type='text']")))
            zn_input.clear()
            zn_input.send_keys(numero_parcelle)
        except Exception:
            pass
        files_before = len(os.listdir(target_dir))
        zn_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//div[@id='generetion_rapport_zn_panel_content']//a[contains(@class, 'btn-primary')]")))
        zn_btn.click()
        wait_for_new_file(target_dir, files_before)

        emit("📦 فك الضغط وتنظيم الملفات...")
        extract_and_organize_zips(target_dir)

        if callable(on_done):
            on_done(True, "✅ اكتمل التحميل التلقائي بنجاح.")
    except Exception as e:
        if callable(on_done):
            on_done(False, f"❌ خطأ أثناء التحميل التلقائي: {e}")
    finally:
        if driver is not None:
            try:
                driver.quit()
            except Exception:
                pass


def run_auto_downloader_thread(missing_numbers, current_audited_directory_path, on_status=None, on_done=None):
    """
    Plugin entrypoint:
    - missing_numbers: list like ['123', '284'] OR csv string '123,284'
    - current_audited_directory_path: active audited root path
    """
    if isinstance(missing_numbers, (list, tuple)):
        numero_parcelle = ",".join(str(x).strip() for x in missing_numbers if str(x).strip())
    else:
        numero_parcelle = str(missing_numbers or "").strip()
    target_dir = os.path.join(current_audited_directory_path, "Livrables_IFE")
    threading.Thread(
        target=_run,
        args=(numero_parcelle, target_dir, on_status, on_done),
        daemon=True,
    ).start()
