from langchain_ollama import OllamaLLM
from langchain.prompts import PromptTemplate
import requests
import re
from typing import Dict, Any


class AdvancedDeliveryBot:
    def __init__(self):
        self.setup_llm()
        self.conversation_state = {}
        self.api_base_url = "http://127.0.0.1:8000"

    def setup_llm(self):
        """Setup Ollama LLM for natural responses"""
        try:
            # Use any Ollama model you pulled (gemma, llama3, mistral, etc.)
            self.llm = OllamaLLM(model="gemma:2b", temperature=0.7)

            # Create prompt template
            self.prompt_template = PromptTemplate(
                input_variables=["context", "user_input"],
                template=(
                    "You are a helpful and friendly delivery assistant chatbot.\n"
                    "You help customers check their delivery times and provide excellent customer service.\n\n"
                    "Context: {context}\n\n"
                    "Customer: {user_input}\n"
                    "Assistant:"
                )
            )

            print("✅ Successfully initialized Ollama with Gemma-2B model")
            self.use_advanced_llm = True

        except Exception as e:
            print(f"❌ Failed to load Ollama LLM: {e}")
            self.use_advanced_llm = False

    def get_response(self, user_input: str, session_id: str) -> str:
        """Get response using advanced LLM or fallback to rule-based"""
        user_input = user_input.lower().strip()

        # Init session state
        if session_id not in self.conversation_state:
            self.conversation_state[session_id] = {
                "stage": "welcome",
                "context": "Customer just started conversation"
            }

        state = self.conversation_state[session_id]

        # Extract phone number
        phone_match = re.search(r'\b\d{10,11}\b', user_input)
        if phone_match and state["stage"] in ["welcome", "ask_phone"]:
            phone_number = phone_match.group()
            return self.process_phone_number(phone_number, session_id)

        # Use LLM for natural responses
        if self.use_advanced_llm:
            try:
                context = f"Stage: {state['stage']}, Previous context: {state.get('context', '')}"

                if state["stage"] == "welcome":
                    if any(word in user_input for word in ["delivery", "time", "when", "track", "status", "package", "order"]):
                        state["stage"] = "ask_phone"
                        context += " Customer asking about delivery time, need to ask for phone number."

                    response = self.llm.invoke(
                        self.prompt_template.format(context=context, user_input=user_input)
                    )

                    if state["stage"] == "ask_phone":
                        response += "\n\nTo check your delivery status, please provide your phone number (10-11 digits)."

                    return self.clean_response(response)

                elif state["stage"] == "ask_phone":
                    context += " Customer needs to provide a valid phone number for delivery tracking."
                    response = self.llm.invoke(
                        self.prompt_template.format(context=context, user_input=user_input)
                    )
                    return self.clean_response(response + "\n\nPlease provide a valid phone number (10-11 digits).")

            except Exception as e:
                print(f"🔥 LLM API error: {e}")
                pass  # fallback

        # Rule-based fallback
        return self.get_rule_based_response(user_input, session_id)

    def clean_response(self, response: str) -> str:
        """Clean and format LLM response"""
        response = re.sub(r'Customer:|Assistant:|Human:|AI:', '', response).strip()
        sentences = response.split('. ')
        unique_sentences = []
        for sentence in sentences:
            if sentence not in unique_sentences:
                unique_sentences.append(sentence)
        response = '. '.join(unique_sentences)
        if len(response) > 350:
            response = response[:350] + "..."
        return response

    def get_rule_based_response(self, user_input: str, session_id: str) -> str:
        """Fallback rule-based responses"""
        state = self.conversation_state[session_id]
        if state["stage"] == "welcome":
            if any(word in user_input for word in ["delivery", "time", "track", "status", "package", "order"]):
                state["stage"] = "ask_phone"
                return ("Hello! 👋 I can help you check your package delivery time.\n"
                        "Please provide your phone number (10-11 digits).")
            elif any(word in user_input for word in ["hello", "hi", "hey"]):
                return "Hello! 🚚 I can help you check delivery times and track your orders. How can I assist you today?"
            else:
                return "Hi there! 📦 Ask me about your delivery or provide your phone number to track your order."
        elif state["stage"] == "ask_phone":
            return "Please provide a valid phone number (10-11 digits) to check your delivery status."
        else:
            if any(word in user_input for word in ["thank", "bye"]):
                state["stage"] = "welcome"
                return "You're welcome! Have a great day! 😊"
            else:
                state["stage"] = "welcome"
                return "I can help you check delivery times. Just ask about your delivery or provide your phone number!"

    def process_phone_number(self, phone_number: str, session_id: str) -> str:
        """Process phone number and get delivery prediction"""
        try:
            # ✅ Correct: Use POST request
            response = requests.post(f"{self.api_base_url}/predict_customer_delivery/{phone_number}")
            print("DEBUG RESPONSE:", response.status_code, response.text)

            if response.status_code == 404:
                self.conversation_state[session_id]["stage"] = "welcome"
                return "❌ No orders found for this phone number."
            elif response.status_code == 200:
                data = response.json()
                if data.get("status") == "delivered":
                    self.conversation_state[session_id]["stage"] = "welcome"
                    return "✅ Your package has already been delivered!"
                if self.use_advanced_llm:
                    return self.format_prediction_with_llm(data, phone_number, session_id)
                else:
                    return self.format_prediction_basic(data, phone_number, session_id)
            else:
                return f"❌ Error: {response.status_code} - {response.text}"

        except requests.exceptions.ConnectionError:
            return "❌ Unable to connect to delivery service."
        except Exception as e:
            return f"❌ Unexpected error: {e}"

    def format_prediction_with_llm(self, data: Dict[str, Any], phone_number: str, session_id: str) -> str:
        """Format prediction response using LLM"""
        try:
            context = (
                f"Phone: {phone_number}\n"
                f"Estimated delivery time: {data['predicted_time_hours']:.1f} hours\n"
                f"Confidence: {data['confidence_score'] * 100:.1f}%\n"
                f"Distance: {data['distance_km']} km\n"
                f"Method: {data['delivery_method']}\n"
                f"Weather: {data['weather_conditions']['description']}\n"
                f"Traffic: {data['traffic_conditions']}\n"
            )
            response = self.llm.invoke(
                self.prompt_template.format(context="Delivery prediction details", user_input=context)
            )
            self.conversation_state[session_id]["stage"] = "welcome"
            return self.clean_response(response)
        except:
            return self.format_prediction_basic(data, phone_number, session_id)

    def format_prediction_basic(self, data: Dict[str, Any], phone_number: str, session_id: str) -> str:
        """Basic fallback formatting"""
        return (f"📦 Delivery Prediction for {phone_number}\n"
                f"⏰ ETA: {data['predicted_time_hours']:.1f} hours\n"
                f"🚲 Method: {data['delivery_method']}")


if __name__ == "__main__":
    bot = AdvancedDeliveryBot()
    session = "test_session_123"
    print("Bot:", bot.get_response("Hello, I want to check my delivery time", session))
    print("\nBot:", bot.get_response("My number is 01837373224", session))
