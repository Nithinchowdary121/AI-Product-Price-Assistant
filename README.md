# AI Product Price Assistant

A beginner-friendly Python project demonstrating **AI tool/function calling** with the Google Gemini API. A user asks a question in natural language, Gemini decides whether it needs product-catalogue information, and the Python function `get_product_price()` looks up the requested item in a local JSON file.

> **Note:** This project uses sample prices stored locally. It does not fetch live prices from online stores.

## Features

- Ask product questions in natural language
- Gemini 3.5 Flash Lite function calling with a real Python function
- Local product catalogue stored in `products.json`
- Case-insensitive product-name matching
- Helpful response when a product is not in the catalogue
- API key loaded from `.env`, not hard-coded in the source

## Project structure

```text
AI-Product-Price-Assistant/
├── main.py             # Gemini integration and manual tool-use loop
├── products.json       # Local sample product catalogue
├── requirements.txt    # Python dependencies
├── .env.example        # Example environment-variable file
├── .gitignore          # Excludes secrets and temporary files
└── README.md           # Project documentation
```

## Requirements

- Python 3.11 or newer
- A Google Gemini API key
- Internet connection for Gemini API requests

## Setup and installation

### 1. Clone the repository

Replace `YOUR-USERNAME` with your GitHub username:

```bash
git clone https://github.com/Nithinchowdary121/AI-Product-Price-Assistant.git
cd AI-Product-Price-Assistant
```

### 2. Create a virtual environment (recommended)

**Windows:**

```bash
py -m venv .venv
.venv\Scripts\activate
```

**macOS/Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Get and configure your Gemini API key

1. Open [Google AI Studio](https://aistudio.google.com/apikey).
2. Create or copy your Gemini API key.
3. Copy `.env.example` and rename the copy to `.env`.
4. Put your key in `.env`:

```env
GEMINI_API_KEY=your_actual_api_key
```

**Never upload `.env`, publish your API key, or paste it into GitHub.** The `.gitignore` file excludes `.env` from Git.

### 5. Run the project

```bash
python main.py
```

## Example interaction

```text
=======================================================
          AI PRODUCT PRICE ASSISTANT
=======================================================
Ask about a product in the local catalogue.
Example: What is the price of HP Laptop?
Type 'exit' to stop.

You: What is the price of HP Laptop?

Assistant: The HP Laptop is listed at ₹55,000.
It is an HP 15-inch laptop for everyday productivity.

You: Tell me the price of Logitech Mouse.

Assistant: The Logitech Mouse costs ₹799.

You: What is the price of iPhone?

Assistant: I could not find iPhone in the catalogue.
Available products: HP Laptop, Dell Monitor, Logitech Mouse,
Mechanical Keyboard, Samsung SSD.
```

The exact wording can vary because Gemini writes the final response. The project is configured to use `gemini-3.5-flash-lite`.

## How the tool-use loop works

The project uses **manual function calling**. Gemini chooses and requests a tool, but Python—not Gemini—executes the function.

1. **User request:** The user enters a question, such as "What is the price of HP Laptop?"
2. **Tool declaration:** `price_function` tells Gemini the tool name, what it does, and the input it requires (`product_name`). This declaration does not execute Python code.
3. **AI decision:** The first `generate_content()` request sends the question and tool declaration to Gemini. Gemini can respond with a function call.
4. **Python execution:** The program reads the function name and arguments from `first_response.function_calls`, then calls `get_product_price(product_name)`.
5. **Tool response:** Python wraps the returned dictionary in `types.Part.from_function_response()` and adds it to the conversation as a tool message.
6. **Final AI response:** The program sends the conversation—including Gemini's function-call message and the Python result—back to Gemini. Gemini turns the result into a natural-language answer.

### Tool-use flow

```text
User asks a product question
          |
          v
Gemini receives question + tool declaration
          |
          v
Gemini requests get_product_price("HP Laptop")
          |
          v
Python executes get_product_price()
          |
          v
Python reads products.json and returns the result
          |
          v
Tool result is sent back to Gemini
          |
          v
Gemini explains the result to the user
```

### Important concept

The model does **not** directly open or read `products.json`. It requests the declared tool. The Python application performs the lookup and sends the result back to the model. This separation between the AI's decision and the program's tool execution is the core idea of tool calling.

## Code explanation

### `get_product_price(product_name)`

- Opens `products.json`.
- Loads the JSON list into Python.
- Compares the requested name with each product name.
- Returns product details when a match is found.
- Otherwise returns a not-found message and the available product names.

### `price_function`

Defines the tool Gemini can request:

- `name`: the Python tool's name.
- `description`: explains when the tool should be used.
- `parameters_json_schema`: describes the required `product_name` input.

### `ask_gemini(user_question)`

This function implements the tool-use loop:

- Creates the user's message.
- Sends the question and tool declaration to Gemini.
- Checks whether Gemini requested a function call.
- Executes the requested Python function.
- Sends the function result back to Gemini.
- Returns Gemini's final text response.

### `main()`

Runs the command-line interface repeatedly until the user types `exit` or `quit`.

## Add your own products

Add another object to `products.json`:

```json
{
  "name": "USB-C Hub",
  "price_inr": 1799,
  "description": "Multiport USB-C adapter."
}
```

Keep the JSON syntax valid, including commas between product objects.

## Troubleshooting

| Problem | What to check |
|---|---|
| `GEMINI_API_KEY is missing` | Ensure `.env` exists beside `main.py` and contains the key |
| `ModuleNotFoundError` | Activate the virtual environment and install `requirements.txt` |
| Invalid JSON message | Check commas, quotation marks, and brackets in `products.json` |
| API/model error | Check internet, API-key validity, quota, and model availability in AI Studio |
| Product not found | Use a product name exactly as listed in `products.json` (letter case does not matter) |

## Technologies used

- Python
- Google Gemini API
- Google Gen AI Python SDK (`google-genai`)
- JSON
- `python-dotenv`

## Learning outcomes

By completing this project, I learned how to:

- Connect a Python application to the Gemini API.
- Declare a Python function as an AI-callable tool.
- Understand the difference between tool declaration and tool execution.
- Read function-call arguments returned by an AI model.
- Execute a Python function and pass its structured result back to the model.
- Build a basic tool-using AI application.

## Internship task

- **Track:** Beginner
- **Quest:** 1 – Your first tool-using AI
- **Objective:** Build a simple script where an AI model can call one function and explain the tool-use loop.

---

Developed as a learning project for the Nexlevr Agentic AI Developer Internship.
