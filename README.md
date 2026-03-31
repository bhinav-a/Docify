# AI Document Classifier 🚀

## Problem Statement
When digitizing physical archives or receiving bulk user uploads, individuals and organizations are often faced with vast amounts of unstructured, assorted documents (e.g., identity cards, medical reports, legal agreements, receipts, and CVs) in raw image or PDF formats. 

Manually parsing through these files to read the text, identify what kind of document it is, and then move it into appropriately named folders is a highly tedious, error-prone, and time-consuming process.

## The Approach & Solution
This project automates the entire document sorting pipeline by creating a bridge between **Optical Character Recognition (OCR)** algorithms and the contextual reasoning reasoning capabilities of **Large Language Models (LLMs)**.

We structured the solution into four major pillars:

1. **Intelligent Text Extraction (`ocr_utils.py`)** 
   - A robust pipeline that takes in raw image files and uses the `OCR.space` API to extract all visible text.
   - It is designed with redundancy, automatically bypassing SSL errors and falling back to alternative OCR engines if the primary attempt fails.

2. **Contextual AI Classification (Google Gemini)**
   - Because standard OCR output can be messy (typos, bad scans, formatting loss), simple keyword-matching algorithms often fail. 
   - We forward the raw OCR text to the **Gemini 3 Flash Preview** model along with a strict prompt and contextual hints. For instance, the AI is taught that a sequence of 12 digits combined with demographic data usually represents an *Aadhaar Identity Card*, even if the word "Aadhaar" is illegible. The AI evaluates the context and responds with exactly one standardized category string.

3. **Automated File Routing Logic (FastAPI Backend)**
   - The intelligence is wrapped in an asynchronous **Python FastAPI** web server (`app.py`). 
   - Upon receiving an upload from the frontend, it invokes the classification pipeline. Once the category is identified, the server automatically generates a localized folder (e.g., `identity_document/` or `medical_report/`) inside the `classified_documents` directory and permanently saves the file there.
   - It also exposes endpoints to interact with the file system (viewing, listing, deleting files).

4. **Premium Interactive Dashboard (Frontend UIs)**
   - To make the system user-friendly, we built a **sleek, glassmorphic Single Page Application (SPA)** using HTML, CSS, and Vanilla JavaScript.
   - Users can drag and drop files into an upload zone, watch a polished loading animation while the AI analyzes the document, and immediately see the results.
   - The UI includes a real-time expanding document library layout, where users can browse, preview, and delete their intelligently categorized documents visually.

## Tech Stack Used
- **Backend:** Python, FastAPI, Uvicorn, Python-Multipart
- **AI Intelligence:** Google GenAI SDK (`gemini-3-flash-preview`), OCR.space, `requests`
- **Frontend Design:** Vanilla HTML5, CSS3 (Mesh gradients, Glassmorphism panels, Hover Animations), JavaScript, Google *Outfit* Font
