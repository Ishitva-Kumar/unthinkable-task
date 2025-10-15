import gradio as gr
import random
import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client()

products = [
    {"name": "Blue Cotton T-Shirt", "price": 20, "description": "Casual short-sleeve tee", "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "White Graphic T-Shirt", "price": 25, "description": "Printed slogan tee", "image": "https://images.unsplash.com/photo-1523205771623-e0faa4d2813d?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Black V-Neck T-Shirt", "price": 18, "description": "Slim-fit V-neck", "image": "https://images.unsplash.com/photo-1581655353564-df123a1eb820?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Red Polo T-Shirt", "price": 30, "description": "Button-up casual polo", "image": "https://images.unsplash.com/photo-1578932254927-b2b6d7e7a3a9?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Green Oversized T-Shirt", "price": 22, "description": "Loose-fit streetwear", "image": "https://images.unsplash.com/photo-1551028719-00167b16eac5?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Gray Striped T-Shirt", "price": 19, "description": "Horizontal stripes", "image": "https://images.unsplash.com/photo-1542272604-787c3835535d?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Navy Long-Sleeve T-Shirt", "price": 28, "description": "Thermal base layer", "image": "https://images.unsplash.com/photo-1583745782718-cdd66ca0e77d?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Pink Basic T-Shirt", "price": 15, "description": "Soft crew-neck", "image": "https://images.unsplash.com/photo-1551024506-0bccd828d307?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Yellow Short-Sleeve T-Shirt", "price": 17, "description": "Bright summer tee", "image": "https://images.unsplash.com/photo-1519432325857-92c5f8b9b3b2?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Purple Pocket T-Shirt", "price": 23, "description": "Utility style with pocket", "image": "https://images.unsplash.com/photo-1584684242827-2d1c1c7d5e16?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Orange Athletic T-Shirt", "price": 26, "description": "Performance fabric", "image": "https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Brown Vintage T-Shirt", "price": 21, "description": "Retro faded look", "image": "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "t-shirt"},
    {"name": "Hooded Sweatshirt", "price": 40, "description": "Fleece-lined hoodie in black", "image": "https://images.unsplash.com/photo-1524685228387-614b6322a4d5?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "sweatshirt"},
    {"name": "Crewneck Sweatshirt", "price": 35, "description": "Cozy gray pullover", "image": "https://images.unsplash.com/photo-1542272604-787c3835535d?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "sweatshirt"},
    {"name": "Zip-Up Sweatshirt", "price": 38, "description": "Lightweight navy option", "image": "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?ixlib=rb-4.0.3&auto=format&fit=crop&w=400&q=80", "category": "sweatshirt"}
]

def recommend_products(user_behavior, num_recs=3):
    if not user_behavior:
        recs = random.sample(products, num_recs)
    else:
        keywords = user_behavior.lower().split()
        scored_products = []
        for p in products:
            score = sum(1 for kw in keywords if kw in p["name"].lower() or kw in p["description"].lower())
            if score > 0:
                scored_products.append((score, p))
        if scored_products:
            scored_products.sort(key=lambda x: x[0], reverse=True)
            recs = [p for _, p in scored_products[:num_recs]]
        else:
            recs = random.sample(products, num_recs)
    return recs

def generate_explanation(product, user_behavior):
    prompt = f"Explain why {product['name']} is recommended to this user based on their behavior: '{user_behavior}'. Keep it concise (2-3 sentences) and engaging for e-commerce."
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return response.text
    except Exception as e:
        return f"This {product['name']} ($ {product['price']}) matches your interest in {user_behavior.split()[0] if user_behavior else 'casual apparel'} due to its comfortable fabric and versatile style."

def ecommerce_interface(user_behavior):
    recs = recommend_products(user_behavior)
    product_cards = []
    explanations = []
    images = []
    for rec in recs:
        card_html = f"""
        <div style="border: 1px solid #ddd; padding: 10px; margin: 10px; border-radius: 8px; width: 200px; text-align: center;">
            <img src="{rec['image']}" style="width: 100%; height: 200px; object-fit: cover;" alt="{rec['name']}">
            <h3>{rec['name']}</h3>
            <p>${rec['price']}</p>
            <p>{rec['description']}</p>
        </div>
        """
        product_cards.append(card_html)
        explanations.append(generate_explanation(rec, user_behavior))
        images.append(rec['image'])
    
    output_html = "<h2>Recommended Products</h2>" + "".join(product_cards) + "<h2>Why These Recommendations?</h2>" + "<br>".join(explanations)
    return output_html, images

with gr.Blocks(title="E-commerce Recommender", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# Apparel Recommender Dashboard")
    gr.Markdown("Enter your shopping behavior or preferences (e.g., 'I like blue t-shirts for casual wear') to get personalized recommendations.")
    
    with gr.Row():
        input_text = gr.Textbox(label="Your Behavior/Preferences", placeholder="Describe your style...", lines=2)
    
    submit_btn = gr.Button("Get Recommendations", variant="primary")
    
    with gr.Row():
        output_view = gr.HTML(label="Recommendations Dashboard")
        gallery_view = gr.Gallery(label="Product Images", columns=3, rows=1, height="auto")
    
    submit_btn.click(
        fn=ecommerce_interface,
        inputs=input_text,
        outputs=[output_view, gallery_view]
    )

if __name__ == "__main__":
    demo.launch(share=True, server_name="0.0.0.0", server_port=7860)
