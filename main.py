import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load the API key from .env.
load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GEMINI_API_KEY is missing. Copy .env.example to .env "
        "and add your Gemini API key."
    )

# Find products.json in the same folder as this script.
PRODUCTS_FILE = Path(__file__).with_name("products.json")

# Create the Gemini API client.
client = genai.Client(api_key=API_KEY)

# Model used for this project.
MODEL_NAME = "gemini-3.5-flash-lite"


def get_product_price(product_name: str) -> dict:
    """Find a product by name and return its details from products.json."""
    try:
        with PRODUCTS_FILE.open("r", encoding="utf-8") as file:
            products = json.load(file)
    except FileNotFoundError:
        return {"found": False, "message": "products.json was not found."}
    except json.JSONDecodeError:
        return {"found": False, "message": "products.json contains invalid JSON."}

    # casefold() makes the comparison case-insensitive.
    search_name = product_name.strip().casefold()

    for product in products:
        if product["name"].strip().casefold() == search_name:
            return {
                "found": True,
                "name": product["name"],
                "price_inr": product["price_inr"],
                "currency": "INR",
                "description": product["description"],
                "source": "Local products.json file",
            }

    return {
        "found": False,
        "message": f"I could not find '{product_name}' in the catalogue.",
        "available_products": [item["name"] for item in products],
    }


# Describe the Python function to Gemini.
# This is only a declaration: it does not run the function.
price_function = types.FunctionDeclaration(
    name="get_product_price",
    description=(
        "Find the price and description of a product in the local catalogue. "
        "Use this tool when the user asks about a product's price or details. "
        "Never invent prices."
    ),
    parameters_json_schema={
        "type": "OBJECT",
        "properties": {
            "product_name": {
                "type": "STRING",
                "description": "The product name to search for.",
            }
        },
        "required": ["product_name"],
    },
)

product_tool = types.Tool(function_declarations=[price_function])


def ask_gemini(user_question: str) -> str:
    """Send a question to Gemini, run its requested tool, and get its answer."""

    # 1. Start the conversation with the user's question.
    conversation = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_question)],
        )
    ]

    config = types.GenerateContentConfig(
        tools=[product_tool],
        temperature=0.2,
        system_instruction=(
            "You are a helpful product price assistant. "
            "Use get_product_price whenever the user asks for a product price "
            "or catalogue details. Never guess or invent prices. "
            "If a product is not found, list the available products. "
            "All prices are in Indian rupees (INR)."
        ),
    )

    # 2. Ask Gemini. It may respond with a function call.
    first_response = client.models.generate_content(
        model=MODEL_NAME,
        contents=conversation,
        config=config,
    )

    # If Gemini answered directly, no tool call was needed.
    if not first_response.function_calls:
        return first_response.text or "I could not generate a response."

    # 3. Preserve Gemini's function-call message in the conversation.
    model_response_content = first_response.candidates[0].content
    conversation.append(model_response_content)

    # 4. Execute each function call requested by Gemini.
    tool_response_parts = []

    for function_call in first_response.function_calls:
        if function_call.name == "get_product_price":
            arguments = function_call.args or {}
            product_name = arguments.get("product_name", "")
            result = get_product_price(product_name)

            # 5. Wrap the Python result as a function response for Gemini.
            tool_response_parts.append(
                types.Part.from_function_response(
                    name=function_call.name,
                    response={"result": result},
                )
            )

    if not tool_response_parts:
        return "Gemini requested an unsupported tool."

    # Add the tool result to the conversation.
    conversation.append(
        types.Content(role="user", parts=tool_response_parts)
    )

    # 6. Send the tool result back to Gemini so it can explain it.
    final_response = client.models.generate_content(
        model=MODEL_NAME,
        contents=conversation,
        config=config,
    )

    return final_response.text or "The tool ran, but Gemini returned no text."


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("=" * 55)
    print("          AI PRODUCT PRICE ASSISTANT")
    print("=" * 55)
    print("Ask about a product in the local catalogue.")
    print("Example: What is the price of HP Laptop?")
    print("Type 'exit' to stop.\n")

    while True:
        question = input("You: ").strip()

        if question.casefold() in {"exit", "quit"}:
            print("Assistant: Goodbye!")
            break

        if not question:
            print("Assistant: Please enter a question.\n")
            continue

        try:
            answer = ask_gemini(question)
            print(f"\nAssistant: {answer}\n")
        except Exception as error:
            print(f"\nSomething went wrong: {error}\n")
            print("Check your API key, internet connection, quota, and model access.\n")


if __name__ == "__main__":
    main()
