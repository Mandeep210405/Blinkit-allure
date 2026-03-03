import os
from datetime import datetime

class ScreenshotUtil:

    @staticmethod
    def capture(driver, folder, name="failure"):
        # timestamp = datetime.now().strftime("%H_%M_%S")
        os.makedirs(folder, exist_ok=True)

        path = f"{folder}/{name}.png"
        driver.save_screenshot(path)
        
        return path
    