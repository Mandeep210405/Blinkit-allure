import pytest
import allure
from pages.blinkit_page import BLINKITPage
from utils.actions import Actions
from utils.driver_factory import DriverFactory
from utils.logger import get_logger
import os


@pytest.fixture(scope="module")
def setup():
    logger, log_dir = get_logger("Blinkit_Execution")
    driver = DriverFactory.get_driver("chrome")
    actions = Actions(driver, logger)
    yield driver, actions, logger, log_dir
    driver.quit()


@allure.feature("Blinkit Availability Check")
class TestBLINKITFlow:

    @allure.story("Search products from Excel and check availability")
    def test_execute(self, setup):
        driver, actions, logger, log_dir = setup

        logger.info("Starting Blinkit application flow")

        excel_file_path = f"{log_dir}/WEB_Results.xlsx"

        page = BLINKITPage(actions, driver, logger, log_dir, table_name="Web_Results")

        driver.get("https://blinkit.com/")

        page.serach_from_excel(excel_file_path)
