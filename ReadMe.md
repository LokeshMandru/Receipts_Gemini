# Gemini Document Extractor

This project is an Intelligent Document Processing (IDP) tool that uses Google's Gemini Flash model to extract structured data from unstructured documents (PDFs and Images). 

It is designed to handle multi-page PDFs or individual images, detect specific fields (configurable via prompt), and export the results to an Excel file.

## Features
- **Multi-Format Support**: Accepts `.pdf`, `.jpg`, `.png`, `.jpeg`.
- **Batch Processing**: Can process a single file or an entire folder of documents.
- **AI-Powered**: Uses Gemini 1.5 Flash (or 2.0) for high-speed, low-cost OCR and entity extraction.
- **Structured Output**: Automatically compiles data into an organized Excel (`.xlsx`) file.

## Prerequisites

### Python Version
* **Recommended**: Python 3.11.0
* **Supported**: Python 3.x+

### System Dependencies
* **Poppler**: This project uses `pdf2image` which requires Poppler to be installed on your system.
    * *Windows*: Download binary, extract, and add `bin` folder to PATH.
    * *Mac*: `brew install poppler`
    * *Linux*: `sudo apt-get install poppler-utils`

## Setup & Installation

1.  **Clone the Repository**
    ```bash
    git clone <your-repo-url>
    cd <your-repo-folder>
    ```

2.  **Install Python Packages**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Configuration**
    Create a `.env` file in the root directory and add your Google Gemini API key:
    ```ini
    GEMINI_API_KEY=your_actual_api_key_here
    ```

## How to Run

1.  **Prepare Input**
    * Open `main.py`.
    * Locate the `INPUT_PATH` variable at the top.
    * Set it to the path of your target file or folder.
    * *Default*: It looks for a folder named `./input`.

2.  **Execute the Script**
    ```bash
    python main.py
    ```

3.  **Check Output**
    * The extracted data will be saved in the `output/` folder as `extracted_data.xlsx`.

## Configuration

### Changing the Prompt
To extract different data (e.g., invoices instead of receipts), modify the `prompt` string inside the `extract_data` function in `main.py`.

**Current Default Fields:**
* Merchant Name
* Date
* Total Amount
* Currency

### Input Types
The script creates a list of files to process based on your `INPUT_PATH`:
* **Single File**: If you point to `document.pdf`, it processes only that file.
* **Directory**: If you point to `documents/`, it iterates through all valid images/PDFs in that folder.

## License
[MIT](https://choosealicense.com/licenses/mit/)