import os
import requests
import google.generativeai as genai
from dotenv import load_dotenv

# Load Environment Variables
load_dotenv()

def generate_dashboard_summary(record_count, target, trend, anomalies, user_api_key="", future_predictions=None):
    """ Generates a high-level strategic report using either Gemini or Hugging Face fallback """
    
    # Priority 1: Check for Hugging Face (User's request to switch)
    hf_key = os.getenv("HUGGINGFACE_API_KEY", "")
    if hf_key:
        return generate_hf_summary(record_count, target, trend, anomalies, hf_key, future_predictions)
    
    # Priority 2: Use Gemini if HF is not configured
    active_key = user_api_key if user_api_key else os.getenv("GEMINI_API_KEY", "")
    if not active_key:
        return "<p class='text-amber-500 font-bold'>AI API Key Missing. Please provide either `GEMINI_API_KEY` or `HUGGINGFACE_API_KEY` in your .env file.</p>"
    
    return generate_gemini_summary(record_count, target, trend, anomalies, active_key, future_predictions)

def generate_gemini_summary(record_count, target, trend, anomalies, api_key, future_predictions):
    extra_context = str(future_predictions[:5]) if future_predictions else "No ML predictions available"
    prompt = f"""You are a World-Class Strategic Business Intelligence Analyst. Generate a comprehensive HTML report.
Data Context:
- Dataset Scope: {record_count} total observations.
- Primary KPI: '{target}'.
- ML Trend Vector: {trend}.
- Volatility Markers: {anomalies} instances.
- Forecast: {extra_context}.

Requirements:
1. Return ONLY valid HTML (div content).
2. Use professional corporate vocabulary.
3. Use Tailwind CSS classes.
4. Sections: Executive Overview, Trend Analysis, Risk Assessment, Strategic Roadmap.
"""
    try:
        genai.configure(api_key=api_key)
        for model_name in ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"]:
            try:
                model = genai.GenerativeModel(model_name)
                res = model.generate_content(prompt)
                if res and res.text:
                    return res.text.replace("```html", "").replace("```", "").strip()
            except Exception:
                continue
    except Exception as e:
        print(f"Gemini Global Failure: {e}")
    
    return "<p class='text-red-500'>Gemini API Failure. Switching to Hugging Face or checking configuration is recommended.</p>"

def generate_hf_summary(record_count, target, trend, anomalies, hf_key, future_predictions):
    """ Uses Hugging Face Inference API (Llama-3) to generate the report """
    API_URL = "https://api-inference.huggingface.co/models/meta-llama/Meta-Llama-3-8B-Instruct"
    headers = {"Authorization": f"Bearer {hf_key}"}
    
    extra_context = str(future_predictions[:5]) if future_predictions else "No ML predictions available"
    
    # HF models work best with specific instruction formats
    prompt = f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\nYou are a professional business analyst. Output only valid HTML using Tailwind CSS.<|eot_id|><|start_header_id|>user<|end_header_id|>\n\nGenerate a strategic report for {target}. Data: {record_count} records, {trend} trend, {anomalies} anomalies. Forecast: {extra_context}. Include Executive Overview, Trend Analysis, and Strategic Roadmap.<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n<div class='p-6 bg-slate-900/50 border border-slate-800 rounded-3xl'>"

    try:
        response = requests.post(API_URL, headers=headers, json={"inputs": prompt, "parameters": {"max_new_tokens": 1000, "temperature": 0.7}}, timeout=20)
        result = response.json()
        
        if isinstance(result, list) and len(result) > 0:
            text = result[0].get("generated_text", "")
            # Extract only the assistant's part if the model repeats the prompt
            if "<|assistant|>" in text:
                text = text.split("<|assistant|>")[-1]
            return text.strip()
        elif "error" in result:
            return f"<p class='text-red-500'>Hugging Face Error: {result['error']}</p>"
    except Exception as e:
        return f"<p class='text-red-500'>Hugging Face Connection Error: {str(e)}</p>"
    
    return "<p class='text-red-500'>Hugging Face failed to return a valid report.</p>"

def generate_chat_response(prompt_text, context_data, user_api_key=""):
    """ Contextual chatbot injection linked to GenAI Core """
    # Check for keys in order: user_api_key -> HUGGINGFACE -> GEMINI
    active_key = user_api_key if user_api_key else os.getenv("HUGGINGFACE_API_KEY", os.getenv("GEMINI_API_KEY", ""))
    
    # If the key looks like a Hugging Face token (starts with hf_ or is long), use HF API
    if active_key.startswith("hf_") or "HUGGINGFACE" in active_key or len(active_key) > 40:
        API_URL = "https://api-inference.huggingface.co/models/meta-llama/Meta-Llama-3-8B-Instruct"
        headers = {"Authorization": f"Bearer {active_key}"}
        prompt = f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\nYou are a helpful AI assistant. Use the provided context to answer the user's question concisely.<|eot_id|><|start_header_id|>user<|end_header_id|>\n\nContext: {context_data}\nUser: {prompt_text}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n"
        
        try:
            response = requests.post(API_URL, headers=headers, json={"inputs": prompt, "parameters": {"max_new_tokens": 500, "temperature": 0.7}}, timeout=15)
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                text = result[0].get("generated_text", "")
                if "<|assistant|>" in text:
                    text = text.split("<|assistant|>")[-1]
                return text.strip()
            elif "error" in result:
                return f"Hugging Face Error: {result['error']}"
        except Exception as e:
            return f"Hugging Face Connection Error: {str(e)}"
        
        return "Hugging Face failed to return a valid response."

    # Otherwise, assume it's a Gemini key
    genai.configure(api_key=active_key)
    for model_name in ["gemini-1.5-flash", "gemini-pro"]:
        try:
            model = genai.GenerativeModel(model_name)
            res = model.generate_content(f"Context: {context_data}\nUser: {prompt_text}")
            if res and res.text:
                return res.text
        except Exception:
            continue
    return "AI Chat offline. Please verify API configuration."
