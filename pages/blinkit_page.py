from locators.blinkit_locators import BLINKITLocators as Locators
from utils.screenshots import ScreenshotUtil as ss
from utils.excel_util import ExcelUtils
from utils.zip import Ziping
import re
import os

class BLINKITPage:

    def __init__(self, actions,driver,logger,log_dir,table_name):
        self.a = actions
        self.driver = driver
        self.table_name = table_name
        self.logger = logger
        self.log_dir = log_dir
        self.excel = ExcelUtils(logger)
        self.zip = Ziping(logger)

    @staticmethod
    def get_test_data(pincodes, skus):
        for pincode in pincodes:
            for sku in skus:
                yield pincode, sku


    @staticmethod
    def trim_string(text):
        pattern = r"^(.*?)\s*(?:\([^)]*\))?\s*(\d+\s?(?:kg|g|ml|L))\s*-\s*(Rs\.?\s?\d+)\s*$"
        
        match = re.match(pattern, text)

        if not match:
            return None

        return {
            "name": match.group(1),
            "quantity": match.group(2),
            "price": match.group(3)
        }

    def set_location(self, pincode):

        self.a.set_text(Locators.SEARCH_LOCATION,pincode)
        self.a.click(Locators.FIRST_LOCATION)

        self.logger.info(f"=====================Search for {pincode}=====================")

    def serach_from_excel(self,excel_file_path):
        
        self.excel.create_workbook_if_not_exists(excel_file_path)
        self.excel.create_sheet_if_not_exists(excel_file_path,"Web_Results")
        input_excel_path = "Input_Data/Pincode_And_SKU_Read.xlsx"
        list_pincodes = self.excel.list_read_excel(input_excel_path,"Pincodes","Pincode")
        list_skus = self.excel.list_read_excel(input_excel_path,"SKUs","SKU")
        
        for i, pincode in enumerate(list_pincodes):

            if i != 0:
                self.a.click(Locators.LOGO)
                self.a.click(Locators.LOCATION_CONTAINER)

            self.set_location(pincode)  
            self.a.click(Locators.SEARCH_BTN)

            for sku in list_skus:
                self.search_product(pincode, sku,excel_file_path)


    def prod_available(self,pincode,sku_name,sku_quantity,excel_file_path):

        self.a.click(Locators.ADD_CART)
        ts = os.path.basename(os.path.dirname(self.log_dir))
        ss_folder=os.path.join(self.log_dir, f"screenshots/Verified_Screenshots/{pincode}")
        ss_name = f"{pincode}_{sku_name}_{sku_quantity}_FOUND_{ts}"
        ss.capture(self.driver,ss_folder,ss_name)

        data = {
        "Pincode": pincode,
        "SKU": sku_name,
        "Weight": sku_quantity,
        "Status": "AVAILABLE"
        }

        self.excel.write_data_row(excel_file_path, "Web_Results", data)

        self.a.click(Locators.MINUS)
        self.a.click(Locators.SEARCH_BTN)
    
    def prod_out_of_stock(self,pincode,sku_name,sku_quantity,excel_file_path):
        ts = os.path.basename(os.path.dirname(self.log_dir))
        ss_folder=os.path.join(self.log_dir, f"screenshots/Verified_Screenshots/{pincode}")
        ss_name = f"{pincode}_{sku_name}_{sku_quantity}_OUT_OF_STOCK_{ts}"
        ss.capture(self.driver,ss_folder,ss_name)

        data = {
        "Pincode": pincode,
        "SKU": sku_name,
        "Weight": sku_quantity,
        "Status": "OUT_OF_STOCK"
        }

        self.excel.write_data_row(excel_file_path, "Web_Results", data)

        self.a.click(Locators.SEARCH_BTN)

    def prod_not_available(self,pincode,sku_name,sku_quantity,excel_file_path):
        
        ts = os.path.basename(os.path.dirname(self.log_dir))
        ss_folder=os.path.join(self.log_dir, f"screenshots/Verified_Screenshots/{pincode}")
        ss_name = f"{pincode}_{sku_name}_{sku_quantity}_NOT_FOUND_{ts}"
        ss.capture(self.driver,ss_folder,ss_name)

        data = {
        "Pincode": pincode,
        "SKU": sku_name,
        "Weight": sku_quantity,
        "Status": "NOT_AVAILABLE"
        }

        self.excel.write_data_row(excel_file_path, "Web_Results", data)
    
    def search_product(self,pincode, sku,excel_file_path):

        data = self.trim_string(sku)

        sku_name = data["name"]
        sku_quantity = data["quantity"]
        sku_price = data["price"]

        self.a.set_text(Locators.SEARCH_PRODUCT,sku_name)

        self.a.scroll_to_load_all()

        product_xpath = f"""
//div[contains(@class,'tw-flex-col')]
[.//div[contains(normalize-space(),'{sku_name}')]
 and .//div[contains(normalize-space(),'{sku_quantity}')]]
"""
 
        product_found = self.a.is_clickable(product_xpath)

        if not product_found:
            return self.prod_not_available(pincode,sku_name,sku_quantity,excel_file_path)

        self.a.click(product_xpath) 

        stock_check = self.a.is_clickable(Locators.ADD_CART)
        
        if not stock_check:
            return self.prod_out_of_stock(pincode,sku_name,sku_quantity,excel_file_path)


        self.prod_available(pincode,sku_name,sku_quantity,excel_file_path)
        
        

        
                

 

        
      






    
    