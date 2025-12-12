# MathOCR --- Fine-Tuned Gemma-3-4B Vision Model for Handwritten Math → LaTeX

**Author:** Milad Rasooli\
**Email:** miladradsooli1304@gmail.com\
**GitHub:** https://github.com/miladrasooli1304\
**License:** MIT

## Overview

MathOCR is an end-to-end pipeline for converting handwritten
mathematical expressions into LaTeX using a fine-tuned **Gemma-3-4B
Vision model**.\
The model was fine-tuned using **Unsloth** for **500 training steps** on
a Google Colab T4 GPU.

This project includes:

-   Fine-tuning Gemma-3-4B Vision using Unsloth\
-   Dataset: **unsloth/LaTeX_OCR** with **68,686** image--text pairs\
-   LoRA-based lightweight fine-tuning\
-   FastAPI backend served publicly using **Ngrok tunneling**\
-   Desktop GUI built with **PyQt6**\
-   LoRA model weights included in `/lora_model/`

------------------------------------------------------------------------

## Features

-   Vision--Language Fine-Tuning\
-   Low-memory LoRA Training\
-   Full Math OCR Pipeline (Image → LaTeX)\
-   Public API Exposure using **Ngrok Secure Tunnel**\
-   Desktop GUI (PyQt6) for real-time conversion\
-   Works on any cloud or GPU environment

------------------------------------------------------------------------

## Project Structure

    project_root/
    ├── fine-tune_model_gemma3_4b.ipynb
    ├── making_API.ipynb
    ├── app_ocr.py
    ├── lora_model/
    └── README.md

------------------------------------------------------------------------

# Fine-Tuning Details

Dataset loaded with:

``` python
from datasets import load_dataset
dataset = load_dataset("unsloth/LaTeX_OCR", split="train")
```

The fine-tuning used LoRA configuration and ran for:

    Training steps: 500
    Training time: 6033 seconds (~100 minutes)
    Peak memory: 6.18 GB

------------------------------------------------------------------------

# API Deployment (Ngrok + FastAPI)

This project uses **Ngrok Secure Tunneling** to expose the FastAPI
server running on Colab (or any machine) to the public internet.

### 🔑 IMPORTANT: Ngrok Token Setup

Users **must**:

1.  Go to **https://ngrok.com**
2.  Create an account (free)
3.  Copy their authentication token
4.  Replace the placeholder:

``` python
NGROK_TOKEN = "****"
ngrok.set_auth_token(NGROK_TOKEN)
```

without the token, Ngrok will NOT work.

### Example API URL Output

    API is ready and public!
    Public URL: https://example-id.ngrok-free.dev/latex

This URL is used inside the GUI application.

------------------------------------------------------------------------

# Desktop Application (PyQt6)

The file **app_ocr.py** contains a full PyQt6 graphical interface.

To connect the GUI to the server, users must replace:

``` python
self.API_URL = "https://YOUR-NGROK-ID.ngrok-free.dev/latex"
```

This connects the GUI to the cloud model via:

### **Remote Inference via Ngrok Cloud Tunneling**

Workflow: 1. User uploads an image in the GUI\
2. Image is sent to the API endpoint\
3. Colab/server runs OCR → LaTeX\
4. Result is returned and displayed to the user

------------------------------------------------------------------------

# Installation

Install dependencies:

    pip install unsloth fastapi uvicorn pyngrok pillow torch trl datasets transformers peft accelerate pyqt6

------------------------------------------------------------------------

# Usage

### Start API (on Colab or any server)

Run:

    making_API.ipynb

### Run GUI (on local machine)

    python app_ocr.py

Paste the Ngrok API URL into the GUI code before running.

------------------------------------------------------------------------

# License

MIT License

------------------------------------------------------------------------

# Author

**Milad Rasooli**\
Email: *miladradsooli1304@gmail.com*\
GitHub: *https://github.com/miladrasooli1304*
