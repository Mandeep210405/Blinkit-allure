import zipfile
import os

class Ziping:

    def __init__(self,logger):
        self.logger = logger

    def create_zip(self, log_dir):

        run_time = os.path.basename(log_dir)

        zip_path = os.path.join(log_dir, f"{run_time}.zip")

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:

            for item in os.listdir(log_dir):
                item_path = os.path.join(log_dir, item)

                if item == f"{run_time}.zip":
                    continue

                if os.path.isfile(item_path):
                    zipf.write(item_path, item)

                elif os.path.isdir(item_path):
                    for foldername, subfolders, filenames in os.walk(item_path):
                        for filename in filenames:
                            file_path = os.path.join(foldername, filename)

                            arcname = os.path.relpath(file_path, log_dir)
                            zipf.write(file_path, arcname)

        self.logger.info(f"Zip Created at {zip_path}")
        return zip_path
