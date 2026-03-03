from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
import tempfile

class DriverFactory:    

    @staticmethod
    def get_driver(browser):

        browser = browser.lower()

        prefs = {
                "credentials_enable_service": False,
                "profile.password_manager_enabled": False,
                "profile.password_manager_leak_detection": False,

                "profile.default_content_setting_values.notifications": 2,
                "profile.default_content_setting_values.geolocation": 2,
                "profile.default_content_setting_values.media_stream_camera": 2,
                "profile.default_content_setting_values.media_stream_mic": 2,


                "profile.default_content_setting_values.popups": 0,
                "download.prompt_for_download": False,
                "safebrowsing.enabled": True,


                "plugins.always_open_pdf_externally": True,


                "autofill.profile_enabled": False,
                "autofill.credit_card_enabled": False
            }
         
    
        if browser == "chrome":
            options = ChromeOptions()

            options.add_experimental_option("prefs", prefs)

            # # Create clean temporary Chrome profile
            # temp_profile = tempfile.mkdtemp()
            # options.add_argument(f"--user-data-dir={temp_profile}")

            # Extra hard-disable flags
            options.add_argument("--disable-notifications")
            options.add_argument("--disable-save-password-bubble")
            options.add_argument("--disable-features=PasswordLeakDetection")
            options.add_argument("--disable-features=PasswordManagerOnboarding")

            driver = webdriver.Chrome(options=options)

        elif browser == "edge":
            options = EdgeOptions()
            
            options.add_experimental_option("prefs", prefs)

            # # Create clean temporary Chrome profile
            # temp_profile = tempfile.mkdtemp()
            # options.add_argument(f"--user-data-dir={temp_profile}")

            # Extra hard-disable flags
            options.add_argument("--disable-notifications")
            options.add_argument("--disable-save-password-bubble")
            options.add_argument("--disable-features=PasswordLeakDetection")
            options.add_argument("--disable-features=PasswordManagerOnboarding")

            driver = webdriver.Edge(options=options)

        elif browser == "firefox":
            options = FirefoxOptions()

            options.set_preference("signon.rememberSignons", False)
            options.set_preference("signon.autofillForms", False)
            options.set_preference("signon.generation.enabled", False)

            options.set_preference("dom.webnotifications.enabled", False)
            options.set_preference("media.navigator.permission.disabled", True)
            options.set_preference("geo.enabled", False)

            options.set_preference("browser.download.panel.shown", False)
            options.set_preference("browser.helperApps.neverAsk.saveToDisk", "application/pdf")

            options.set_preference("dom.disable_open_during_load", False)
            driver = webdriver.Firefox(options=options)

        else:
            raise ValueError(f"Unsupported browser: {browser}")

        driver.maximize_window()
        return driver
