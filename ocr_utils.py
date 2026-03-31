import os
import json
import re
import requests
import shutil
import urllib3
from dotenv import load_dotenv

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
load_dotenv()

# OCR.space API key
OCR_SPACE_API_KEY = os.getenv("OCR_SPACE_API_KEY", "K88815191088957")


def extract_text_from_image(image_path):
    """
    Extract raw text from an image using OCR.space API.
    Returns the full detected text as a string.
    """
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    payload = {
        'isOverlayRequired': False,
        'apikey': OCR_SPACE_API_KEY,
        'language': 'eng',
        'scale': True,
        'isTable': False,
        'OCREngine': 2,  # Engine 2 is better for dense text
    }

    with open(image_path, 'rb') as f:
        response = requests.post(
            'https://api.ocr.space/parse/image',
            files={os.path.basename(image_path): f},
            data=payload,
            timeout=30,
            verify=False
        )

    result = json.loads(response.content.decode())

    if result.get('OCRExitCode') == 1 and result.get('ParsedResults'):
        raw_text = result['ParsedResults'][0].get('ParsedText', '')
        print(f"✅ OCR.space extracted text ({len(raw_text)} chars)")
        return raw_text
    else:
        error = result.get('ErrorMessage') or result.get('ErrorDetails', 'Unknown error')
        # Try with Engine 1 as fallback
        payload['OCREngine'] = 1
        with open(image_path, 'rb') as f:
            response = requests.post(
                'https://api.ocr.space/parse/image',
                files={os.path.basename(image_path): f},
                data=payload,
                timeout=30,
                verify=False
            )
        result = json.loads(response.content.decode())
        if result.get('OCRExitCode') == 1 and result.get('ParsedResults'):
            raw_text = result['ParsedResults'][0].get('ParsedText', '')
            print(f"✅ OCR.space (Engine 1 fallback) extracted text ({len(raw_text)} chars)")
            return raw_text
        raise Exception(f"OCR.space error: {error}")


def classify_document(image_path):
    """
    Extract text using OCR and classify document using Gemini.
    Moves the image to a folder based on its classification.
    """
    labels = [
        "resume cv biodata with skills education experience",
        "invoice bill receipt with amount payment details",
        "medical report prescription diagnosis hospital",
        "legal document agreement contract policy terms",
        "academic certificate marksheet degree university",
        "official letter or email communication",
        "news article or general report",
        "identity document like id card aadhaar pan passport",
        "other"
    ]

    raw_text = extract_text_from_image(image_path)
    print(f"📝 OCR text:\n{raw_text[:300]}...")

    if not raw_text.strip():
        classification = "other"
    else:
        try:
            import google.generativeai as genai
            api_key = os.getenv("GEMINI_API_KEY")
            if not api_key:
                print("⚠️ GEMINI_API_KEY not set")
                classification = "other"
            else:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel("gemini-3-flash-preview")

                prompt = f"""You are an advanced AI document classifier. Analyze the following OCR text which may contain typos or be messy (e.g., 'GOVER MENT OFIDL' = Government of India, 12-digit number = Aadhaar, 10-character alphanumeric = PAN).

Classify the document into EXACTLY one of the following labels:
{json.dumps(labels, indent=2)}

OCR TEXT:
{raw_text}

Look for dates, demographic details, names, or identification numbers. If you see demographic data along with a unique identifier number (like a 12 digit number), it is an identity document.
Return ONLY the exact label string from the list above, nothing else. Do not add quotes, markdown, or explanation."""

                response = model.generate_content(prompt)
                classification = response.text.strip().lower()
                print(f"🧠 Gemini Raw Output: '{classification}'")
                
                # Validation to ensure it's exactly one of the labels
                valid_label = False
                for label in labels:
                    if classification == label.lower() or classification in label.lower() or label.lower() in classification:
                        classification = label
                        valid_label = True
                        break
                
                if not valid_label:
                    classification = "other"
                    
        except Exception as e:
            print(f"⚠️ Gemini classification failed ({e})")
            classification = "other"

    label_to_folder = {
        "resume cv biodata with skills education experience": "resume_cv",
        "invoice bill receipt with amount payment details": "invoice_receipt",
        "medical report prescription diagnosis hospital": "medical_report",
        "legal document agreement contract policy terms": "legal_document",
        "academic certificate marksheet degree university": "academic_certificate",
        "official letter or email communication": "official_letter",
        "news article or general report": "news_report",
        "identity document like id card aadhaar pan passport": "identity_document",
        "other": "other"
    }
    target_folder = label_to_folder.get(classification, "other")
    
    # Ensure directory exists relative to project root
    base_dir = os.path.dirname(os.path.abspath(__file__))
    docs_dir = os.path.join(base_dir, "classified_documents", target_folder)
    os.makedirs(docs_dir, exist_ok=True)
    
    # Make a copy
    file_name = os.path.basename(image_path)
    destination_path = os.path.join(docs_dir, file_name)
    
    # Copy if it's not the exact same path
    if os.path.abspath(image_path) != os.path.abspath(destination_path):
        shutil.copy2(image_path, destination_path)
        print(f"✅ Saved to {target_folder}/{file_name}")

    return {
        "classification": target_folder,
        "full_label": classification,
        "raw_text": raw_text[:500] + "..." if len(raw_text) > 500 else raw_text,
        "saved_path": destination_path,
        "file_name": file_name
    }