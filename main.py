import os
import json
from io import BytesIO
import pandas as pd
from PIL import Image
from pdf2image import convert_from_path
from dotenv import load_dotenv
import google.generativeai as genai

# CONFIGURATION

# Update this path to your specific file or folder
INPUT_PATH = "./input"  
OUTPUT_DIR = "output"
OUTPUT_FILE = "extracted_data.xlsx"
MODEL_NAME = "models/gemini-2.0-flash" 

# LOAD ENV

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY not found in .env file")

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel(MODEL_NAME)

# UTILITY: FILE OR FOLDER HANDLING

def get_input_files(input_path):
    if os.path.isfile(input_path):
        return [input_path]
    elif os.path.isdir(input_path):
        return [
            os.path.join(input_path, f)
            for f in os.listdir(input_path)
            if os.path.isfile(os.path.join(input_path, f))
        ]
    else:
        # Create input directory if it doesn't exist for user convenience
        os.makedirs(input_path, exist_ok=True)
        print(f"Created input directory at: {input_path}. Please place files there.")
        return []

# LOAD IMAGES FROM PDF / IMAGE

def load_images(file_path):
    images = []
    # Note: Poppler must be installed for pdf2image to work
    if file_path.lower().endswith(".pdf"):
        try:
            pages = convert_from_path(file_path, dpi=300)
            images.extend(pages)
        except Exception as e:
            print(f"Error converting PDF {file_path}: {e}")
    elif file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.tiff', '.bmp')):
        images.append(Image.open(file_path))
    return images

# GEMINI OCR FUNCTION

def extract_data(image_bytes):
    # GENERIC PROMPT: Users can modify this for their specific needs
    prompt = """
    You are an intelligent document processing agent.
    
    INSTRUCTIONS:
    - Analyze the image and extract key information.
    - If there are multiple items/receipts, extract them as a list.
    
    FIELDS TO EXTRACT:
    - Merchant/Entity Name
    - Date
    - Total Amount
    - Currency
    
    OUTPUT FORMAT:
    Return ONLY valid JSON.
    {
      "items": [
        { "merchant": null, "date": null, "amount": null, "currency": null }
      ]
    }
    """

    try:
        response = model.generate_content(
            [
                prompt,
                {
                    "mime_type": "image/jpeg",
                    "data": image_bytes
                }
            ],
            generation_config={"temperature": 0}
        )
        return response.text
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return "{}"

# PARSE GEMINI RESPONSE

def parse_response(response_text):
    try:
        clean = response_text.replace("```json", "").replace("```", "").strip()
        data = json.loads(clean)
        return data.get("items", [])
    except Exception as e:
        print(f"JSON Parse Error: {e}")
        return []


# MAIN EXECUTION

def main():
    final_rows = []
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    input_files = get_input_files(INPUT_PATH)
    
    if not input_files:
        print("No files found to process.")
        return

    print(f"Found {len(input_files)} files to process...")

    for file_path in input_files:
        file_name = os.path.basename(file_path)
        print(f"Processing: {file_name}")

        images = load_images(file_path)

        for page_idx, image in enumerate(images, start=1):
            buffer = BytesIO()
            image.save(buffer, format="JPEG")
            image_bytes = buffer.getvalue()

            response_text = extract_data(image_bytes)
            extracted_items = parse_response(response_text)

            for item_idx, item in enumerate(extracted_items, start=1):
                # Flattening the dictionary for Excel
                row = {
                    "Source_File": file_name,
                    "Page": page_idx,
                    "Item_Index": item_idx,
                    **item # Unpacks the dictionary keys (merchant, date, etc.)
                }
                final_rows.append(row)

    if final_rows:
        df = pd.DataFrame(final_rows)
        output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILE)
        df.to_excel(output_path, index=False)
        print("Extraction completed successfully!")
        print(f"Output saved to: {output_path}")
    else:
        print("No data extracted.")

if __name__ == "__main__":
    main()