from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
    ElementClickInterceptedException,
    StaleElementReferenceException,
    ElementNotInteractableException,
    WebDriverException
)
from utils.exceptions import AutomationException
from selenium.webdriver.common.action_chains import ActionChains
import time

class Actions:

    def __init__(self, driver,logger, timeout=10 ):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)
        self.logger = logger

    # PRIVATE: Scroll helper
    def _scroll_to_element(self, element):
        try:
            self.driver.execute_script(
                "arguments[0].scrollIntoView({block:'center', inline:'nearest'});",
                element
            )
        except WebDriverException as e:
            self.logger.warning(
                "Scroll failed, continuing without scroll", exc_info=True
            )

    # DOUBLE-CLICK
    def double_click(self, xpath):
        try:
            self.logger.info(f"Attempting double click on: {xpath}")

            element = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )

            self._scroll_to_element(element)

            ActionChains(self.driver).double_click(element).perform()

            self.logger.info(f"Double Click successful: {xpath}")

        except (ElementClickInterceptedException, StaleElementReferenceException) as e:
            self.logger.warning(
                f"ActionChains double click failed, trying JS double click: {xpath}",
                exc_info=False
            )

            try:
                element = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, xpath))
                )

                self._scroll_to_element(element)

                self.driver.execute_script("""
                    var evt = new MouseEvent('dblclick', {
                        bubbles: true,
                        cancelable: true,
                        view: window
                    });
                    arguments[0].dispatchEvent(evt);
                """, element)

                self.logger.info(f"JS Double Click successful: {xpath}")

            except Exception as js_error:
                self.logger.error(
                    f"JS double click also failed for: {xpath}",
                    exc_info=True
                )
                raise AutomationException(
                    f"Double click failed for element: {xpath}"
                ) from js_error

        except (TimeoutException, NoSuchElementException) as e:
            self.logger.error(
                f"Element not found or not clickable: {xpath}",
                exc_info=True
            )
            raise AutomationException(
                f"Element not clickable: {xpath}"
            ) from e

        except Exception as e:
            self.logger.critical(
                f"Unexpected error during double click: {xpath}",
                exc_info=True
            )
            raise AutomationException(
                f"Unexpected double click failure: {xpath}"
            ) from e

    def scroll_to_load_all(self):
        last_height = self.driver.execute_script("return document.body.scrollHeight")

        while True:
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)  # wait for loading

            new_height = self.driver.execute_script("return document.body.scrollHeight")

            if new_height == last_height:
                break

            last_height = new_height
   
    # CLICK
    def click(self, xpath):
        try:
            self.logger.info(f"Attempting click on: {xpath}")

            element = self.wait.until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
            self._scroll_to_element(element)
            element.click()
            

            self.logger.info(f"Click successful: {xpath}")

        except (ElementClickInterceptedException, StaleElementReferenceException) as e:
            self.logger.warning(
                f"Selenium click failed, trying JS click: {xpath}",
                exc_info=False
            )
            try:
                element = self.wait.until(
                    EC.presence_of_element_located((By.XPATH, xpath))
                )
                self._scroll_to_element(element)
                self.driver.execute_script("arguments[0].click();", element)
                self.logger.info(f"JS click successful: {xpath}")

            except Exception as js_error:
                self.logger.error(
                    f"JS click also failed for: {xpath}", exc_info=True
                )
                raise AutomationException(
                    f"Click failed for element: {xpath}"
                ) from js_error

        except (TimeoutException, NoSuchElementException) as e:
            self.logger.error(
                f"Element not found or not clickable: {xpath}",
                exc_info=True
            )
            raise AutomationException(
                f"Element not clickable: {xpath}"
            ) from e

        except Exception as e:
            self.logger.critical(
                f"Unexpected error during click: {xpath}",
                exc_info=True
            )
            raise AutomationException(
                f"Unexpected click failure: {xpath}"
            ) from e

    # SET TEXT
    def set_text(self, xpath, value):
        try:
            self.logger.info(f"Setting text on {xpath} | Value: {value}")

            element = self.wait.until(
                EC.presence_of_element_located((By.XPATH, xpath))
            )
            self._scroll_to_element(element)
            element.clear()
            element.send_keys(value)

            self.logger.info(f"Text set successfully on {xpath}")

        except (TimeoutException, NoSuchElementException) as e:
            self.logger.error(
                f"Text field not found: {xpath}", exc_info=True
            )
            raise AutomationException(
                f"Unable to set text on: {xpath}"
            ) from e

        except ElementNotInteractableException as e:
            self.logger.error(
                f"Element not interactable: {xpath}", exc_info=True
            )
            raise AutomationException(
                f"Element not interactable: {xpath}"
            ) from e

        except Exception as e:
            self.logger.critical(
                f"Unexpected error while setting text: {xpath}",
                exc_info=True
            )
            raise AutomationException(
                f"Unexpected set_text failure: {xpath}"
            ) from e

    # SET DATE
    def set_date(self, xpath, value):
        try:
            self.logger.info(f"Setting date on {xpath} | Value: {value}")

            element = self.wait.until(
                EC.presence_of_element_located((By.XPATH, xpath))
            )
            self._scroll_to_element(element)
            self.driver.execute_script(
                "arguments[0].value = arguments[1];", element, value
            )

            self.logger.info(f"Date set successfully on {xpath}")

        except (TimeoutException, NoSuchElementException) as e:
            self.logger.error(
                f"Date field not found: {xpath}", exc_info=True
            )
            raise AutomationException(
                f"Unable to set date on: {xpath}"
            ) from e

        except Exception as e:
            self.logger.critical(
                f"Unexpected error while setting date: {xpath}",
                exc_info=True
            )
            raise AutomationException(
                f"Unexpected set_date failure: {xpath}"
            ) from e

    # SELECT DROPDOWN
    def select_dropdown(self, xpath, select_type, value):
        try:
            self.logger.info(
                f"Selecting dropdown [{select_type}] {value} on {xpath}"
            )

            locator = (By.XPATH, xpath)

             # 1. Wait until dropdown exists
            element = self.wait.until(EC.presence_of_element_located(locator))
            self._scroll_to_element(element)

             # 2. Wait until desired option is available
            if select_type == "text":
                self.wait.until(
                lambda d: value in [
                    o.text.strip()
                    for o in Select(d.find_element(*locator)).options
                ]
                )

            elif select_type == "value":
                self.wait.until(
                lambda d: value in [
                    o.get_attribute("value")
                    for o in Select(d.find_element(*locator)).options
                ]
                )

            elif select_type == "index":
                self.wait.until(
                lambda d: len(Select(d.find_element(*locator)).options) > int(value)
                )

            else:
                raise ValueError(f"Invalid select_type: {select_type}")

             # 3. Select now (safe)
            select = Select(element)

            if select_type == "text":
                select.select_by_visible_text(value)
            elif select_type == "value":
                select.select_by_value(value)
            elif select_type == "index":
                select.select_by_index(int(value))
            else:
                raise ValueError(f"Invalid select_type: {select_type}")

            self.logger.info(f"Dropdown selection successful: {xpath}")

        except (TimeoutException, NoSuchElementException) as e:
            self.logger.error(
                f"Dropdown not found: {xpath}", exc_info=True
            )
            raise AutomationException(
                f"Dropdown not found: {xpath}"
            ) from e

        except Exception as e:
            self.logger.critical(
                f"Unexpected dropdown error: {xpath}",
                exc_info=True
            )
            raise AutomationException(
                f"Dropdown selection failed: {xpath}"
            ) from e

    # UPLOAD FILE
    def upload_file(self, xpath, file_path):
        try:
            self.logger.info(f"Uploading file: {file_path} -> {xpath}")

            element = self.wait.until(
                EC.presence_of_element_located((By.XPATH, xpath))
            )
            self._scroll_to_element(element)
            element.send_keys(file_path)

            self.logger.info(f"File uploaded successfully: {file_path}")

        except (TimeoutException, NoSuchElementException) as e:
            self.logger.error(
                f"Upload element not found: {xpath}", exc_info=True
            )
            raise AutomationException(
                f"Upload element not found: {xpath}"
            ) from e

        except Exception as e:
            self.logger.critical(
                f"Unexpected upload error: {xpath}",
                exc_info=True
            )
            raise AutomationException(
                f"File upload failed: {file_path}"
            ) from e


    def verify_text(self, xpath, expected_value, contains=False, hard_assert=True):

        """
        Verifies text of an element.

        :param xpath: XPath of element
        :param expected_value: Expected text
        :param contains: True = partial match, False = exact match
        """

        try:
            self.logger.info(f"Verifying text on {xpath}: {expected_value}")

            element = self.wait.until(
                EC.visibility_of_element_located((By.XPATH, xpath))
            )

            actual_text = element.text.strip()
            self.logger.info(f"Actual text found: {actual_text}")

            if contains:
                result = expected_value in actual_text
            else:
                result = expected_value == actual_text

            if result:
                self.logger.info(f"PASS: Expected '{expected_value}', Got '{actual_text}'")
            else:
                msg = f"FAIL: Expected '{expected_value}', Got '{actual_text}'"
                self.logger.error(msg)

            if hard_assert:
                assert False, msg

            return result

        except Exception as e:
            self.logger.error("Text verification FAILED", exc_info=True)

            if hard_assert:
                raise

            return False

    # def verify_text(self, xpath, expected_value, contains=False):
    #     """
    #     Verifies text of an element.

    #     :param xpath: XPath of element
    #     :param expected_value: Expected text
    #     :param contains: True = partial match, False = exact match
    #     """

    #     try:
    #         self.logger.info(f"Verifying text on {xpath}: {expected_value}")

    #         element = self.wait.until(
    #             EC.visibility_of_element_located((By.XPATH, xpath))
    #         )

    #         actual_text = element.text.strip()
    #         self.logger.info(f"Actual text found: {actual_text}")

    #         if contains:
    #             assert expected_value in actual_text, \
    #                 f"Expected '{expected_value}' in '{actual_text}'"
    #         else:
    #             assert expected_value == actual_text, \
    #                 f"Expected '{expected_value}', but got '{actual_text}'"

    #         self.logger.info("Text verification PASSED")

    #     except Exception as e:
    #         self.logger.error("Text verification FAILED", exc_info=True)
    #         raise

    def is_clickable(self, xpath):
        try:
            self.wait.until(
                EC.element_to_be_clickable((By.XPATH, xpath))
            )
            self.logger.info(f"Element : {xpath} is clickable")
            return True
        except:
            self.logger.info(f"Element : {xpath} is not clickable")
            return False

