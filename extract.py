import os
import zipfile
import time

def extract_fer_fast(zip_path, extract_path):
    """Extracts FER.zip quickly, skipping existing files."""
    if os.path.exists(extract_path):
        print(f"Directory '{extract_path}' already exists. Skipping extraction.")
        return

    os.makedirs(extract_path, exist_ok=True)  # Create the target directory if it doesn't exist

    start_time = time.time()
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        for file_info in zip_ref.infolist():
            target_path = os.path.join(extract_path, file_info.filename)
            if not os.path.exists(target_path): #skip existing files.
                zip_ref.extract(file_info, extract_path)

    end_time = time.time()
    print(f"Extraction completed in {end_time - start_time:.2f} seconds.")

# Example usage:
zip_path = 'FER.zip' # Or 'fer.zip' if running from the backend folder.
extract_path = 'fer_dataset' # Or 'fer_dataset' if running from the backend folder.

extract_fer_fast(zip_path, extract_path)