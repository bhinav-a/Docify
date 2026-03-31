# Document Classifier Plan

The goal is to modify the existing [ocr_utils.py](file:///d:/2026/Projects/Document_Classifier/ocr_utils.py) (which was for medicine) to accept general documents, extract their text, and use Gemini to classify them into specific pre-defined categories. Uploaded images will then be moved or saved to a directory corresponding to their classification. Finally, a web frontend will be built to allow users to interact with this system easily.

## User Review Required
Please review the choice of web backend. I propose using **FastAPI** as it's modern, fast, and handles file uploads efficiently in Python. 

## Proposed Changes

### Core Logic
#### [MODIFY] [d:\2026\Projects\Document_Classifier\ocr_utils.py](file:///d:/2026/Projects/Document_Classifier/ocr_utils.py)
- Remove the medicine-specific logic. 
- Create a new function `classify_document(image_path)`.
- Keep OCR.space extraction logic.
- Prompt Gemini with the extracted text to return one of the predefined labels.
- Include logic to create directories based on the label and copy/move the image there.

#### [NEW] `d:\2026\Projects\Document_Classifier\.env`
Create a clean placeholder `.env` file containing:
```env
OCR_SPACE_API_KEY=
GEMINI_API_KEY=
```
*(You will need to paste your keys here later.)*

### Backend Services
#### [NEW] `d:\2026\Projects\Document_Classifier\app.py`
- Setup a FastAPI server (or Flask if you prefer) to handle API requests.
- Endpoint `/upload` to accept image uploads, call `classify_document`, and return the successful category.

### Frontend Interface
#### [NEW] `d:\2026\Projects\Document_Classifier\static\index.html`
- Building a modern HTML structural layout with a beautiful drag-and-drop upload zone.
#### [NEW] `d:\2026\Projects\Document_Classifier\static\style.css`
- Apply vanilla CSS for styling to make the frontend look engaging and beautiful.
#### [NEW] `d:\2026\Projects\Document_Classifier\static\script.js`
- Add JavaScript logic to call our FastAPI backend and display the result nicely to the user.

## Verification Plan
### Manual Verification
- Place your correct API keys in the `.env` file.
- We will boot up the Python server locally.
- You can upload varying images (e.g., Aadhaar card, receipt) to see if they get classified and moved into the correct folder properly.
